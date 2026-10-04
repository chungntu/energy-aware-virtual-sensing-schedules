"""Section 12: schedule periods longer than the estimator window (P = 64 k samples).

The estimator stays the deployed one: joint Gaussian on non-overlapping 64-sample windows.  With a schedule of period P,
window w of each period (w = 0 .. P/64 - 1) has its own mask, gain matrix and r_cs; the period r_cs is their mean and the
realised NMSE uses gain K_(k mod P/64) on window k.  A node may be off for whole windows.
Same energy RATE for every schedule: E_P = (P/64) |A| (m + c) per period, m = round(q * 64), energy = samples + c * runs.
  stag64       : staggered single bursts of m samples every 64 (the baseline of sections 10-11)
  stagP        : naive long period: one staggered burst per node per P, length (P/64) m + (P/64 - 1) c (saved wake-up
                 energy turned into samples), random phases (median of 5 draws)
  greedyP_c    : c-aware greedy design over the whole period P, one burst (circular run) per node per period; the posterior
                 covariance is block-diagonal over the P/64 windows, so a new sample updates only its own window
                 (block-open look-ahead with b in {2, 4, 8}, lazy evaluation; no phase refinement for any P)
Usage: python period_design.py hardanger <axis> <P> | hbta <pattern> <q> <P> | combine
"""
from __future__ import annotations

import heapq
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
from burst_design import MAIN, Model, WIN, joint_cov  # noqa: E402

C_VALUES = (0, 8, 32)
BLOCKS = (2, 4, 8)


def runs_of(row):
    return int(np.sum(row & ~np.roll(row, 1)))     # whole-period recording = 0 wake-ups (fixed 03/10)


def period_mask(n, P, bursts):
    m = np.zeros((n, P), bool)
    for a, (st, ln) in bursts.items():
        if ln > 0:
            m[a, (st + np.arange(min(ln, P))) % P] = True
    return m


def greedy_period(model, n, A, c, budget, P):
    """Same algorithm as the first version (logs kept in un_use/results_superseded/period_logs_v1_slow), but per-slot gain numerators
    ||S[lost, j]||^2 and the diagonal are kept as vectors (recomputed exactly for the updated window only), the rank-1
    update is done in place with BLAS dger, and each node's run is tracked by (start, length) instead of scanning P."""
    from scipy.linalg.blas import dger
    nW = P // WIN; lost = model.lost; jit = model.jit
    S = [np.asfortranarray(model.J.copy()) for _ in range(nW)]
    num = [np.einsum("jl,jl->j", S[w][:, lost], S[w][:, lost]) for w in range(nW)]      # S symmetric: column gather is contiguous
    dg = [np.diag(S[w]).copy() for w in range(nW)]
    chosen = np.zeros((n, P), bool); start = {int(a): -1 for a in A}; length = {int(a): 0 for a in A}; energy = 0.0
    Al = [int(a) for a in A]

    def add(a, t):
        w, tt = divmod(t, WIN); j = a * WIN + tt
        s = S[w][:, j].copy(); d = s[j] + jit
        S[w] = dger(-1.0 / d, s, s, a=S[w], overwrite_a=True)
        Sl = S[w][:, lost]; num[w] = np.einsum("jl,jl->j", Sl, Sl); dg[w] = np.diag(S[w]).copy()
        chosen[a, t] = True

    def take_slot(a, t):
        if length[a] == 0:
            start[a] = t
        elif t == (start[a] - 1) % P:
            start[a] = t
        length[a] += 1
        add(a, t)

    def block_gain(a, t0, b):
        times = [(t0 + k) % P for k in range(b)]; g = 0.0
        for w in set(t // WIN for t in times):
            idx = np.array([a * WIN + t % WIN for t in times if t // WIN == w])
            Sb = S[w][np.ix_(idx, idx)] + jit * np.eye(len(idx)); Slb = S[w][np.ix_(lost, idx)]
            g += float(np.einsum("ij,ji->", Slb, np.linalg.solve(Sb, Slb.T)))
        return g, times

    heap = []
    for a in A:
        for b in BLOCKS:
            for t0 in range(0, P, 2):
                g, _ = block_gain(a, t0, b)
                heapq.heappush(heap, (-g / (b + c), int(a), t0, b))
    while True:
        rem = budget - energy; best = None
        # single-slot opens on idle nodes (cost 1 + c), vectorised per window
        idle = [a for a in Al if length[a] == 0]
        if idle and 1 + c <= rem + 1e-9:
            loc = (np.array(idle)[:, None] * WIN + np.arange(WIN)[None, :]).ravel()
            for w in range(nW):
                r = num[w][loc] / (dg[w][loc] + jit) / (1.0 + c); k = int(np.argmax(r))
                if best is None or r[k] > best[1]:
                    a, tt = divmod(int(loc[k]), WIN); best = ("slot", float(r[k]), (a, w * WIN + tt), 1.0 + c)
        # extensions of active runs (cost 1; closing the last gap of the period costs 1 - c, the wake-up is refunded)
        for a in Al:
            if 0 < length[a] < P:
                cost = 1.0 - c if length[a] == P - 1 else 1.0
                if cost > rem + 1e-9:
                    continue
                for t in {(start[a] - 1) % P, (start[a] + length[a]) % P}:
                    w, tt = divmod(t, WIN); j = a * WIN + tt
                    g = num[w][j] / (dg[w][j] + jit)
                    r = g / cost if cost > 0 else g * 1e12
                    if best is None or r > best[1]:
                        best = ("slot", float(r), (a, t), cost)
        while heap:
            neg, a, t0, b = heap[0]
            if best is not None and -neg <= best[1]:
                break
            heapq.heappop(heap)
            if length[a] > 0 or b + c > rem + 1e-9 or chosen[a, [(t0 + k) % P for k in range(-1, b + 1)]].any():
                continue
            g, times = block_gain(a, t0, b); r = g / (b + c)
            if not heap or r >= -heap[0][0]:
                if best is None or r > best[1]:
                    best = ("block", r, (a, times), b + c)
                break
            heapq.heappush(heap, (-r, a, t0, b))
        if best is None or best[1] <= 0:
            break
        if best[0] == "slot":
            a, t = best[2]; take_slot(a, t)
        else:
            a, times = best[2]
            for t in times:
                take_slot(a, t)
        energy += best[3]
    return chosen


def evaluate(model, sched, A, c, P, test_sets):
    nW = P // WIN; gains = []
    for w in range(nW):
        mw = sched[:, w * WIN:(w + 1) * WIN]
        if not mw.any():
            gains.append((1.0, np.zeros(0, int), None)); continue
        gains.append(model.gain(mw))
    lost = model.lost
    d = dict(r_cs=float(np.mean([g[0] for g in gains])), samples_per64=float(sched[A].sum() / nW),
             wakeups_per64=float(sum(runs_of(sched[a]) for a in A) / nW), active_nodes=int(np.sum(sched[A].any(axis=1))))
    d["energy_per64"] = d["samples_per64"] + c * d["wakeups_per64"]
    for lab, segs in test_sets.items():
        errs = []
        for Y in segs:
            nw = Y.shape[1] // WIN
            Yw = Y[:, :nw * WIN].reshape(Y.shape[0], nw, WIN).transpose(1, 0, 2).reshape(nw, -1)
            err = en = 0.0
            for k in range(nw):
                r, obs, K = gains[k % nW]; tru = Yw[k, lost]
                pred = Yw[k, obs] @ K if K is not None else np.zeros_like(tru)
                err += float(np.sum((tru - pred) ** 2)); en += float(np.sum(tru ** 2))
            errs.append(err / en)
        d[f"nmse_{lab}"] = float(np.median(errs))
    return d


def run(model, n, A, q, P, test_sets, tag, t0):
    m = max(1, int(round(q * WIN))); nW = P // WIN; out = {}
    rng = np.random.default_rng(11)
    for c in C_VALUES:
        E = nW * len(A) * (m + c); cell = {"E_period": E}
        st64 = [evaluate(model, period_mask(n, WIN, {a: (int(rng.integers(WIN)), m) for a in A}), A, c, WIN, test_sets) for _ in range(5)]
        cell["stag64"] = {k: float(np.median([s[k] for s in st64])) for k in st64[0]}
        L = min(P, nW * m + (nW - 1) * c)
        stP = [evaluate(model, period_mask(n, P, {a: (int(rng.integers(P)), L) for a in A}), A, c, P, test_sets) for _ in range(5)]
        cell["stagP"] = {k: float(np.median([s[k] for s in stP])) for k in stP[0]} | {"burst_len": int(L)}
        cell["greedyP_c"] = evaluate(model, greedy_period(model, n, A, c, E, P), A, c, P, test_sets)
        out[f"c{c}"] = cell
        lab = list(test_sets)[0]
        print(f"[{tag} q={q} P={P} c={c} {time.time() - t0:5.0f}s] " + "  ".join(
            f"{s}: {cell[s][f'nmse_{lab}']:.4f} (wk/64={cell[s]['wakeups_per64']:.1f}, E/64={cell[s]['energy_per64']:.0f})"
            for s in ("stag64", "stagP", "greedyP_c")), flush=True)
    return out


def hardanger(axis: str, P: int) -> None:
    from fir_index import lagged_cov
    from recoverability_core import build_patterns_generic
    t0 = time.time(); ax = {"y_lateral": 0, "z_vertical": 1}[axis]
    c_ = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c_["Y"], c_["present"], c_["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c_["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, ax] for r in tr], WIN // 2), n)
    test = {"storm": [Y[r, :, ax][:, :3584].astype(float) for r in te]}
    pats = {"nina_real": [0, 1, 3, 4, 14, 15, 18, 19], "one_side_east": [0, 3, 5, 7, 9, 11, 13, 14]}
    pats["random_0"] = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"][0]["lost"]
    res = {}
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J, O, 1e-6); model.O = O
        for q in (0.25, 0.1):
            res[f"{pname}|{q}"] = run(model, n, A, q, P, test, f"hardanger {axis} {pname}", t0)
    (RES / "period_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "period_parts" / f"hardanger_{axis}_P{P}.json", "w"), indent=1)


def hbta(pname: str, q: float, P: int) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    O = np.array(pats[pname]); A = np.array([i for i in range(n) if i not in pats[pname]]); model = Model(J, O, 3e-4); model.O = O
    res = run(model, n, A, q, P, test, f"hbta {pname}", t0)
    (RES / "period_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "period_parts" / f"hbta_{pname}_{q}_P{P}.json", "w"), indent=1)


def combine() -> None:
    rows = []
    for f in sorted((RES / "period_parts").glob("*.json")):
        r = json.load(open(f)); parts = f.stem.split("_"); P = int(parts[-1][1:])
        if parts[0] == "hardanger":
            for key, cells in r.items():
                for c, cell in cells.items():
                    rows.append(dict(ds="hardanger", test="storm", key=f"{parts[1]}_{parts[2]}|{key}", P=P, c=int(c[1:]), cell=cell))
        else:
            key = "_".join(parts[1:-1])
            for c, cell in r.items():
                for lab in ("NM", "SM"):
                    rows.append(dict(ds="hbta", test=lab, key=key, P=P, c=int(c[1:]), cell=cell))
    lines = []
    for ds, lab in (("hardanger", "storm"), ("hbta", "NM"), ("hbta", "SM")):
        Ps = sorted({r["P"] for r in rows if r["ds"] == ds})
        lines.append(f"\n**{ds} ({lab})**: median NMSE ratio stag64 / schedule (higher = better); wake-ups per 64 samples (median)\n")
        lines.append("| c | " + " | ".join(f"stagP P={P}" for P in Ps if P > 64) + " | " + " | ".join(f"greedy P={P}" for P in Ps)
                     + " | best P for greedy (count) | wake-ups/64 greedy (" + ", ".join(f"P={P}" for P in Ps) + ") |")
        lines.append("|---|" + "---|" * (len([P for P in Ps if P > 64]) + len(Ps) + 2))
        for c in C_VALUES:
            def med(P, s):
                R = [r for r in rows if r["ds"] == ds and r["test"] == lab and r["c"] == c and r["P"] == P]
                return np.median([r["cell"]["stag64"][f"nmse_{lab}"] / r["cell"][s][f"nmse_{lab}"] for r in R]) if R else float("nan")
            keys = sorted({r["key"] for r in rows if r["ds"] == ds and r["test"] == lab})
            bestP = []
            for k in keys:
                v = {r["P"]: r["cell"]["greedyP_c"][f"nmse_{lab}"] for r in rows if r["ds"] == ds and r["test"] == lab and r["c"] == c and r["key"] == k}
                if len(v) == len(Ps):
                    bestP.append(min(v, key=v.get))
            cnt = ", ".join(f"P={P}: {bestP.count(P)}" for P in Ps)
            wk = ", ".join(f"{np.median([r['cell']['greedyP_c']['wakeups_per64'] for r in rows if r['ds'] == ds and r['test'] == lab and r['c'] == c and r['P'] == P]):.1f}" for P in Ps)
            lines.append(f"| {c} | " + " | ".join(f"{med(P, 'stagP'):.2f}×" for P in Ps if P > 64) + " | "
                         + " | ".join(f"{med(P, 'greedyP_c'):.2f}×" for P in Ps) + f" | {cnt} | {wk} |")
    txt = "\n".join(lines); print(txt)
    (RES / "period_summary.md").write_text(txt, encoding="utf-8")
    json.dump([{k: v for k, v in r.items()} for r in rows], open(RES / "period_rows.json", "w"))


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2], float(sys.argv[3]), int(sys.argv[4]))
    else:
        combine()
