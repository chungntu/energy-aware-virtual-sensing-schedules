"""Section 11: schedule design with the wake-up cost in the objective.

Energy per period (64 samples) = number of recorded samples + c * number of wake-ups (circular runs, summed over nodes).
Budget for every schedule = energy of the plain staggered duty cycle: E_ref = |A| * (m + c), m = round(q * 64).
c in C_VALUES (sample-equivalents per wake-up): at Hardanger (2 Hz) a ~1 s sensor start-up is c ~ 2; at HBTA (100 Hz)
the same start-up is c ~ 100, so c = 8 - 32 is the relevant range there.
Schedules (all evaluated with r_cs and realised NMSE as in section 10):
  burst_sync / burst_stag / burst_opt : equal lengths m on every surviving node (energy = E_ref exactly)
  burst_greedy_c0                     : the section-10 design made at c = 0 (one burst per node, sample budget |A|*m);
                                        its true energy at c is |A|*m + c*wake-ups <= E_ref (unused energy is lost)
  burst_greedy_c                      : one burst per node, designed WITH the cost c at budget E_ref
  runs_greedy_c                       : any number of runs per node, designed with c at budget E_ref
Greedy (ratio of trace reduction of the lost-sample posterior covariance to energy cost):
  single-slot moves: cost 1 + c * (change in the node's number of runs)   (open -> 1+c, extend -> 1, merge -> 1-c)
  block-open moves : a new run of b in {2, 4, 8} consecutive free samples on a node, cost b + c, gain from the block
                     posterior (lazy evaluation with stale upper bounds)
  burst mode: only idle nodes may open (block or single), active nodes may only extend their single run.
  After the burst-mode greedy, one coordinate-descent sweep over the burst phases (energy unchanged).
Usage: python wake_cost_design.py hardanger <axis> | hbta <pattern> <q> | combine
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
from burst_design import MAIN, Model, WIN, burst_mask, joint_cov, opt_phases, realised, wakeups  # noqa: E402

C_VALUES = (0, 2, 8, 32)
BLOCKS = (2, 4, 8)


def runs_of(row):
    """Wake-ups per period = number of circular runs; a node recording the whole period never sleeps, so 0 (fixed 03/10)."""
    return int(np.sum(row & ~np.roll(row, 1)))


def delta_runs(row, t):
    left, right = row[(t - 1) % WIN], row[(t + 1) % WIN]
    if not left and not right:
        return 1
    if left and right:
        return -1                                               # merges two runs, or closes the last gap (1 run -> 0)
    return 0


def greedy_energy(model, n, A, c, budget, burst):
    J = model.J; S = J.copy(); lost = model.lost; jit = model.jit
    chosen = np.zeros((n, WIN), bool); energy = 0.0
    run_count = {a: 0 for a in A}

    def add_slot(j):
        nonlocal S
        s = S[:, j].copy(); S -= np.outer(s, s) / (s[j] + jit)

    def block_gain(a, t0, b):
        idx = np.array([a * WIN + (t0 + k) % WIN for k in range(b)])
        Sb = S[np.ix_(idx, idx)] + jit * np.eye(b); Slb = S[np.ix_(lost, idx)]
        X = np.linalg.solve(Sb, Slb.T)
        return float(np.einsum("ij,ji->", Slb, X)), idx

    heap = []                                                   # lazy block-open candidates: (-stale_ratio, a, t0, b)

    def block_ok(a, t0, b):
        if burst and run_count[a] > 0:
            return False
        slots = [(t0 + k) % WIN for k in range(-1, b + 1)]      # block plus both neighbours must be free (a pure new run)
        return not chosen[a, slots].any()

    for a in A:
        for b in BLOCKS:
            for t0 in range(0, WIN, 2):
                g, _ = block_gain(a, t0, b)
                heapq.heappush(heap, (-g / (b + c), int(a), t0, b))
    while True:
        rem = budget - energy
        # single-slot moves (exact, vectorised)
        cand, cost = [], []
        for a in A:
            row = chosen[a]
            if burst and run_count[a] > 0:
                ts = {(t) for t in range(WIN) if not row[t] and (row[(t - 1) % WIN] or row[(t + 1) % WIN])}
            else:
                ts = {t for t in range(WIN) if not row[t]}
            for t in ts:
                dc = 1 + c * delta_runs(row, t)
                if dc <= rem + 1e-9:
                    cand.append(a * WIN + t); cost.append(dc)
        best = None
        if cand:
            cand = np.array(cand); cost = np.array(cost, float)
            g = np.sum(S[np.ix_(lost, cand)] ** 2, axis=0) / (np.diag(S)[cand] + jit)
            ratio = np.where(cost > 0, g / np.maximum(cost, 1e-12), np.inf)
            k = int(np.argmax(ratio)); best = ("slot", ratio[k], int(cand[k]), cost[k])
        # block-open moves (lazy)
        while heap:
            neg, a, t0, b = heap[0]
            if best is not None and -neg <= best[1]:
                break
            heapq.heappop(heap)
            if b + c > rem + 1e-9 or not block_ok(a, t0, b):
                continue
            gfresh, idx = block_gain(a, t0, b); r = gfresh / (b + c)
            if not heap or r >= -heap[0][0]:
                if best is None or r > best[1]:
                    best = ("block", r, idx, b + c)
                break
            heapq.heappush(heap, (-r, a, t0, b))
        if best is None or best[1] <= 0:
            break
        if best[0] == "slot":
            j = best[2]; a, t = divmod(j, WIN)
            run_count[a] += delta_runs(chosen[a], t); chosen[a, t] = True; add_slot(j); energy += best[3]
        else:
            idx = best[2]; a = int(idx[0] // WIN)
            for j in idx:
                chosen[a, j % WIN] = True; add_slot(int(j))
            run_count[a] += 1; energy += best[3]
            if burst:                                           # drop the node's other open candidates lazily (block_ok)
                pass
    return chosen, energy


def energy_of(mask, A, c):
    return float(mask[A].sum() + c * sum(runs_of(mask[a]) for a in A))


def evaluate(model, mask, A, c, test_sets):
    r, obs, K = model.gain(mask)
    d = dict(r_cs=float(r), wakeups=int(sum(runs_of(mask[a]) for a in A)), samples=int(mask[A].sum()),
             active_nodes=int(np.sum(mask[A].any(axis=1))), energy=energy_of(mask, A, c))
    for lab, segs in test_sets.items():
        d[f"nmse_{lab}"] = float(np.median(realised(segs, obs, K, model.O)))
    return d


def burst_phase_refine(model, n, A, mask, rng):
    lengths, starts = {}, {}
    for a in A:
        row = mask[a]; lengths[a] = int(row.sum())
        if lengths[a] == 0 or lengths[a] == WIN:
            starts[a] = 0; continue
        starts[a] = int(np.flatnonzero(row & ~np.roll(row, 1))[0])
    ph, _ = opt_phases(model, n, A, lengths, rng, sweeps=1, phases=starts)
    return burst_mask(n, {a: (ph[a], lengths[a]) for a in A})


def run_cell(model, n, A, q, test_sets, t0, tag):
    rng = np.random.default_rng(11); m = max(1, int(round(q * WIN))); out = {}
    fixed = {"burst_sync": burst_mask(n, {a: (0, m) for a in A})}
    stag_masks = [burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A}) for _ in range(5)]
    ph, _ = opt_phases(model, n, A, {a: m for a in A}, rng)
    fixed["burst_opt"] = burst_mask(n, {a: (ph[a], m) for a in A})
    from period_design import greedy_period   # fast burst-mode greedy, identical moves (check_accounting_fix.py)
    g0 = greedy_period(model, n, A, 0, len(A) * m, WIN)
    fixed["burst_greedy_c0"] = burst_phase_refine(model, n, A, g0, rng)
    for c in C_VALUES:
        E = len(A) * (m + c); cell = {}
        st = [evaluate(model, msk, A, c, test_sets) for msk in stag_masks]
        cell["burst_stag"] = {k: float(np.median([s[k] for s in st])) for k in st[0]}
        for name, msk in fixed.items():
            cell[name] = evaluate(model, msk, A, c, test_sets)
        gb = greedy_period(model, n, A, c, E, WIN)
        cell["burst_greedy_c"] = evaluate(model, burst_phase_refine(model, n, A, gb, rng), A, c, test_sets)
        gr, _ = greedy_energy(model, n, A, c, E, False)
        cell["runs_greedy_c"] = evaluate(model, gr, A, c, test_sets)
        cell["E_ref"] = E
        out[f"c{c}"] = cell
        key = [k for k in test_sets][0]
        print(f"[{tag} q={q} c={c} {time.time() - t0:5.0f}s] " + "  ".join(
            f"{s}: {cell[s][f'nmse_{key}']:.4f} (E={cell[s]['energy']:.0f}, wk={cell[s]['wakeups']})"
            for s in ("burst_sync", "burst_stag", "burst_opt", "burst_greedy_c0", "burst_greedy_c", "runs_greedy_c")), flush=True)
    return out


def hardanger(axis: str) -> None:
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
            res[f"{pname}|{q}"] = run_cell(model, n, A, q, test, t0, f"hardanger {axis} {pname}")
    (RES / "wake_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "wake_parts" / f"hardanger_{axis}.json", "w"), indent=1)


def hbta(pname: str, q: float) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    O = np.array(pats[pname]); A = np.array([i for i in range(n) if i not in pats[pname]]); model = Model(J, O, 3e-4); model.O = O
    res = run_cell(model, n, A, q, test, t0, f"hbta {pname}")
    (RES / "wake_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "wake_parts" / f"hbta_{pname}_{q}.json", "w"), indent=1)


def combine() -> None:
    order = ("burst_sync", "burst_stag", "burst_opt", "burst_greedy_c0", "burst_greedy_c", "runs_greedy_c")
    lines = []
    rows = []
    for f in sorted((RES / "wake_parts").glob("*.json")):
        r = json.load(open(f))
        if f.stem.startswith("hardanger"):
            cells = {f"{f.stem.replace('hardanger_', '')}|{k}": v for k, v in r.items()}; labs = ["storm"]
        else:
            cells = {f.stem.replace("hbta_", ""): r}; labs = ["NM", "SM"]
        for key, cell in cells.items():
            for lab in labs:
                for cname, d in cell.items():
                    rows.append(dict(dataset=f.stem.split("_")[0], key=key, test=lab, c=int(cname[1:]),
                                     **{s: d[s][f"nmse_{lab}"] for s in order}, **{f"wk_{s}": d[s]["wakeups"] for s in order},
                                     **{f"E_{s}": d[s]["energy"] for s in order}, E_ref=d["E_ref"]))
    json.dump(rows, open(RES / "wake_cost_rows.json", "w"), indent=1)
    for ds, tests in (("hardanger", ["storm"]), ("hbta", ["NM", "SM"])):
        for lab in tests:
            lines.append(f"\n**{ds} ({lab})**: median over cells of the NMSE ratio stag / schedule, and wake-ups (median)\n")
            lines.append("| c | cells | opt | greedy (c = 0 design) | greedy burst (c-aware) | greedy runs (c-aware) | wake-ups stag / burst_c / runs_c | burst_c better than stag | burst_c better than c0-design |")
            lines.append("|---|---|---|---|---|---|---|---|---|")
            for c in C_VALUES:
                R = [r for r in rows if r["dataset"] == ds and r["test"] == lab and r["c"] == c]
                if not R:
                    continue
                f = lambda s: np.median([r["burst_stag"] / r[s] for r in R])  # noqa: E731
                w = lambda s: np.median([r[f"wk_{s}"] for r in R])  # noqa: E731
                lines.append(f"| {c} | {len(R)} | {f('burst_opt'):.2f}× | {f('burst_greedy_c0'):.2f}× | {f('burst_greedy_c'):.2f}× | {f('runs_greedy_c'):.2f}× | "
                             f"{w('burst_stag'):.0f} / {w('burst_greedy_c'):.0f} / {w('runs_greedy_c'):.0f} | "
                             f"{sum(r['burst_greedy_c'] < r['burst_stag'] for r in R)}/{len(R)} | {sum(r['burst_greedy_c'] <= r['burst_greedy_c0'] for r in R)}/{len(R)} |")
    txt = "\n".join(lines); print(txt)
    (RES / "wake_cost_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2], float(sys.argv[3]))
    else:
        combine()
