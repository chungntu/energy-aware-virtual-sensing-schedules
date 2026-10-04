"""Section 10: duty-cycle schedule design with a burst constraint (one contiguous burst per node per period).

Section 5b showed that greedy free-slot schedules designed with r_cs beat staggered bursts 1.6-3.2x, but free slots
need many wake-ups per period.  Here every surviving node may wake up at most ONCE per period (period = window = 64
samples): one contiguous (circular) burst of node-specific length m_a >= 0 and phase; total samples = round(q*64)*|A|.
Schedules compared at the same sample budget:
  burst_sync      : equal lengths, all nodes in phase                         (naive duty cycle)
  burst_stag      : equal lengths, random phases (median of 5 draws)
  burst_opt       : equal lengths, phases by coordinate descent on r_cs       (section 5b)
  burst_greedy    : NEW - lengths and phases by greedy posterior-variance reduction under the one-burst constraint
                    (moves: open a burst on an idle node at any phase, or extend an existing burst by one sample
                    at either end), followed by one coordinate-descent sweep over the burst phases
  slots_greedy    : free slots (no constraint; reference, many wake-ups)
For a periodic schedule aligned with the windows the conditional-Gaussian gain is the same in every window, so r_cs is the
exact expected NMSE under the model and the realised NMSE uses one gain matrix.  Wake-ups = number of circular runs per
node per period, summed over nodes.
  hardanger <axis>      : 26 blind storm records, patterns Nina / one side / random_0, q in (0.25, 0.1), nugget 1e-6 (as 5b)
  hbta <pattern> <q>    : covariance from the 10 UDS records, nugget 3e-4 (CV), realised on the 16 damaged P2 NM/SM
                          segments of section 9 (reported separately for NM and SM)
  combine
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))

WIN = 64


def joint_cov(C, n):
    L = WIN // 2
    J = np.zeros((n * WIN, n * WIN))
    for a in range(WIN):
        for b in range(WIN):
            J[a::WIN, b::WIN] = C[(b - a) + 2 * L]
    return J


class Model:
    def __init__(self, J, O, nug):
        self.J = J; self.lost = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
        self.tr = np.trace(J[np.ix_(self.lost, self.lost)]); self.jit = nug * np.trace(J) / J.shape[0]

    def gain(self, mask):
        obs = np.flatnonzero(mask.reshape(-1))
        Jol = self.J[np.ix_(obs, self.lost)]
        K = np.linalg.solve(self.J[np.ix_(obs, obs)] + self.jit * np.eye(len(obs)), Jol)
        return 1.0 - np.einsum("ij,ij->", Jol, K) / self.tr, obs, K

    def rcs(self, mask):
        return self.gain(mask)[0]


def burst_mask(n, bursts):
    """bursts: {node: (start, length)} -> circular contiguous mask."""
    m = np.zeros((n, WIN), bool)
    for a, (st, ln) in bursts.items():
        if ln > 0:
            m[a, (st + np.arange(ln)) % WIN] = True
    return m


def wakeups(mask):
    return int(sum(np.sum(row & ~np.roll(row, 1)) for row in mask))   # a node recording the whole period never wakes (0)


def opt_phases(model, n, A, lengths, rng, sweeps=2, step=2, phases=None):
    ph = dict(phases) if phases is not None else {a: int(rng.integers(WIN)) for a in A}
    best = model.rcs(burst_mask(n, {a: (ph[a], lengths[a]) for a in A}))
    for _ in range(sweeps):
        improved = False
        for a in A:
            if lengths[a] == 0:
                continue
            for cand in range(0, WIN, step):
                trial = dict(ph); trial[a] = cand
                v = model.rcs(burst_mask(n, {b: (trial[b], lengths[b]) for b in A}))
                if v < best - 1e-12:
                    best, ph, improved = v, trial, True
        if not improved:
            break
    return ph, best


def greedy(model, n, A, budget, burst_constraint):
    """Greedy posterior-variance reduction on the lost samples, with or without the one-burst-per-node constraint."""
    S = model.J.copy(); lost = model.lost; jit = model.jit
    chosen = np.zeros((n, WIN), bool); start = {a: None for a in A}; length = {a: 0 for a in A}
    for _ in range(budget):
        cands = []
        for a in A:
            if not burst_constraint:
                cands += [a * WIN + t for t in range(WIN) if not chosen[a, t]]
            elif length[a] == 0:
                cands += [a * WIN + t for t in range(WIN)]
            elif length[a] < WIN:
                cands += [a * WIN + (start[a] - 1) % WIN, a * WIN + (start[a] + length[a]) % WIN]
        cands = np.array(sorted(set(cands)))
        g = np.sum(S[np.ix_(lost, cands)] ** 2, axis=0) / (np.diag(S)[cands] + jit)
        j = int(cands[int(np.argmax(g))]); a, t = divmod(j, WIN)
        if burst_constraint:
            if length[a] == 0:
                start[a] = t
            elif t == (start[a] - 1) % WIN:
                start[a] = t
            length[a] += 1
        chosen[a, t] = True
        s = S[:, j].copy(); S -= np.outer(s, s) / (s[j] + jit)
    return chosen, start, length


def realised(segs, obs, K, O):
    lost = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O]); errs = []
    for Y in segs:
        nw = Y.shape[1] // WIN
        Yw = Y[:, :nw * WIN].reshape(Y.shape[0], nw, WIN).transpose(1, 0, 2).reshape(nw, -1)
        P = Yw[:, obs] @ K; Tr = Yw[:, lost]
        errs.append(float(np.sum((Tr - P) ** 2) / np.sum(Tr ** 2)))
    return errs


def design_all(model, n, A, q, rng, test_sets):
    m = max(1, int(round(q * WIN))); budget = m * len(A); out = {}

    def record(name, mask, extra=None):
        r, obs, K = model.gain(mask)
        d = dict(r_cs=float(r), wakeups=wakeups(mask[A]), active_nodes=int(np.sum(mask[A].any(axis=1))), samples=int(mask[A].sum()))
        for lab, segs in test_sets.items():
            d[f"nmse_{lab}"] = float(np.median(realised(segs, obs, K, model_O)))
        if extra:
            d.update(extra)
        out[name] = d

    model_O = model.O
    record("burst_sync", burst_mask(n, {a: (0, m) for a in A}))
    st = []
    for _ in range(5):
        msk = burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A}); r, obs, K = model.gain(msk)
        st.append([r] + [float(np.median(realised(segs, obs, K, model_O))) for segs in test_sets.values()])
    st = np.median(np.array(st), axis=0)
    out["burst_stag"] = dict(r_cs=float(st[0]), wakeups=len(A), active_nodes=len(A), samples=budget,
                             **{f"nmse_{lab}": float(v) for lab, v in zip(test_sets, st[1:])})
    ph, _ = opt_phases(model, n, A, {a: m for a in A}, rng)
    record("burst_opt", burst_mask(n, {a: (ph[a], m) for a in A}))
    _, start, length = greedy(model, n, A, budget, True)
    record("burst_greedy_raw", burst_mask(n, {a: (start[a] or 0, length[a]) for a in A}))
    ph, _ = opt_phases(model, n, A, length, rng, sweeps=1, phases={a: (start[a] or 0) for a in A})
    record("burst_greedy", burst_mask(n, {a: (ph[a], length[a]) for a in A}), dict(lengths=[int(length[a]) for a in A]))
    chosen, _, _ = greedy(model, n, A, budget, False)
    record("slots_greedy", chosen)
    return out


def hardanger(axis: str) -> None:
    from fir_index import lagged_cov
    from recoverability_core import build_patterns_generic
    t0 = time.time(); ax = {"y_lateral": 0, "z_vertical": 1}[axis]
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, ax] for r in tr], WIN // 2), n)
    test = {"storm": [Y[r, :, ax][:, :3584].astype(float) for r in te]}
    pats = {"nina_real": [0, 1, 3, 4, 14, 15, 18, 19], "one_side_east": [0, 3, 5, 7, 9, 11, 13, 14]}
    pats["random_0"] = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"][0]["lost"]
    res = {}
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J, O, 1e-6); model.O = O
        for q in (0.25, 0.1):
            res[f"{pname}|{q}"] = design_all(model, n, A, q, np.random.default_rng(11), test)
            print(f"[hardanger {axis} {time.time() - t0:4.0f}s] {pname} q={q}: " + "  ".join(
                f"{k}: r={v['r_cs']:.4f} nmse={v['nmse_storm']:.4f} wk={v['wakeups']}" for k, v in res[f"{pname}|{q}"].items()), flush=True)
    (RES / "burst_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "burst_parts" / f"hardanger_{axis}.json", "w"), indent=1)


def hbta(pname: str, q: float) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    O = np.array(pats[pname]); A = np.array([i for i in range(n) if i not in pats[pname]]); model = Model(J, O, 3e-4); model.O = O
    res = design_all(model, n, A, q, np.random.default_rng(11), test)
    print(f"[hbta {pname} q={q} {time.time() - t0:4.0f}s] " + "  ".join(
        f"{k}: r={v['r_cs']:.4f} NM={v['nmse_NM']:.4f} SM={v['nmse_SM']:.4f} wk={v['wakeups']}" for k, v in res.items()), flush=True)
    (RES / "burst_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "burst_parts" / f"hbta_{pname}_{q}.json", "w"), indent=1)


def combine() -> None:
    order = ("burst_sync", "burst_stag", "burst_opt", "burst_greedy_raw", "burst_greedy", "slots_greedy")
    lines = []
    for f in sorted((RES / "burst_parts").glob("hardanger_*.json")):
        r = json.load(open(f)); lines.append(f"\n**{f.stem}** (NMSE realised on 26 storm records [r_cs]; wake-ups per period)\n")
        lines.append("| Pattern, q | " + " | ".join(order) + " | greedy burst vs stag | vs slots |")
        lines.append("|---|" + "---|" * (len(order) + 2))
        for key, d in r.items():
            lines.append(f"| {key} | " + " | ".join(f"{d[k]['nmse_storm']:.4f} [{d[k]['r_cs']:.3f}] ({d[k]['wakeups']})" for k in order)
                         + f" | {d['burst_stag']['nmse_storm'] / d['burst_greedy']['nmse_storm']:.2f}× | {d['burst_greedy']['nmse_storm'] / d['slots_greedy']['nmse_storm']:.2f}× worse |")
    hb = sorted((RES / "burst_parts").glob("hbta_*.json"))
    if hb:
        lines.append("\n**HBTA** (NMSE realised on 8 damaged NM / 8 damaged SM records; r_cs; wake-ups per period)\n")
        lines.append("| Pattern, q | " + " | ".join(order) + " | greedy burst vs stag (NM / SM) |")
        lines.append("|---|" + "---|" * (len(order) + 1))
        for f in hb:
            d = json.load(open(f)); key = f.stem.replace("hbta_", "")
            lines.append(f"| {key} | " + " | ".join(f"{d[k]['nmse_NM']:.3f} / {d[k]['nmse_SM']:.3f} [{d[k]['r_cs']:.3f}] ({d[k]['wakeups']})" for k in order)
                         + f" | {d['burst_stag']['nmse_NM'] / d['burst_greedy']['nmse_NM']:.2f}× / {d['burst_stag']['nmse_SM'] / d['burst_greedy']['nmse_SM']:.2f}× |")
    txt = "\n".join(lines); print(txt)
    (RES / "burst_design_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2], float(sys.argv[3]))
    else:
        combine()
