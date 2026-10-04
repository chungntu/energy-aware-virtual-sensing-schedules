"""Can r_cs *design* the duty-cycle schedule of the surviving nodes (not only rank errors)?  Hardanger 2 Hz.

Periodic schedules with period = WIN = 64 samples, same energy budget (q * 64 samples per node per period on average):
  burst_sync   : every surviving node records the same contiguous block (naive duty cycle)
  burst_stag   : contiguous blocks, random phase per node (median of 5 draws)
  burst_opt    : contiguous blocks, phases chosen by coordinate descent on r_cs (a priori, healthy data only)
  slots_greedy : free periodic slots (any node, any time), greedy posterior-variance reduction on the lost samples,
                 total budget equal to the others (node rates become unequal)
Because the schedule repeats every window, gauss_joint uses one gain matrix per schedule and r_cs is exact under
the model; realised NMSE is measured on the blind storm records.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import lagged_cov  # noqa: E402
from recoverability_core import build_patterns_generic  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
NINA = [0, 1, 3, 4, 14, 15, 18, 19]
ONESIDE = [0, 3, 5, 7, 9, 11, 13, 14]
WIN = 64


def joint_cov(C, L, n, win):
    J = np.zeros((n * win, n * win))
    for a in range(win):
        for b in range(win):
            J[a::win, b::win] = C[(b - a) + 2 * L]
    return J


class Scorer:
    def __init__(self, J, O):
        self.J = J; self.lost = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
        self.tr = np.trace(J[np.ix_(self.lost, self.lost)]); self.jit = 1e-6 * np.trace(J) / J.shape[0]

    def rcs(self, mask):                       # mask: (n, WIN) bool
        obs = np.flatnonzero(mask.reshape(-1))
        Jol = self.J[np.ix_(obs, self.lost)]
        K = np.linalg.solve(self.J[np.ix_(obs, obs)] + self.jit * np.eye(len(obs)), Jol)
        return 1.0 - np.einsum("ij,ij->", Jol, K) / self.tr, obs, K


def burst_mask(n, A, m, phases):
    mask = np.zeros((n, WIN), bool); t = np.arange(WIN)
    for a, ph in zip(A, phases):
        mask[a] = ((t - ph) % WIN) < m
    return mask


def opt_phases(sc, n, A, m, rng, sweeps=3):
    ph = rng.integers(WIN, size=len(A)); best = sc.rcs(burst_mask(n, A, m, ph))[0]
    for _ in range(sweeps):
        improved = False
        for i in range(len(A)):
            for cand in range(0, WIN, 2):
                trial = ph.copy(); trial[i] = cand
                v = sc.rcs(burst_mask(n, A, m, trial))[0]
                if v < best - 1e-9:
                    best, ph, improved = v, trial, True
        if not improved:
            break
    return ph, best


def greedy_slots(J, O, A, n, budget):
    """Greedy selection of (node, slot) pairs maximising the reduction of tr(posterior cov of lost samples)."""
    lost = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
    cand = np.concatenate([np.arange(a * WIN, (a + 1) * WIN) for a in A])
    S = J.copy(); chosen = []
    jit = 1e-6 * np.trace(J) / J.shape[0]
    for _ in range(budget):
        d = np.diag(S)[cand] + jit
        gain = np.sum(S[np.ix_(lost, cand)] ** 2, axis=0) / d
        gain[np.isin(cand, chosen)] = -1
        j = cand[int(np.argmax(gain))]; chosen.append(j)
        s = S[:, j].copy(); S -= np.outer(s, s) / (s[j] + jit)
    mask = np.zeros(n * WIN, bool); mask[chosen] = True
    return mask.reshape(n, WIN)


def realised(test, mask, obs, K, O):
    errs = []
    for Yt in test:
        T = Yt.shape[1]; nw = T // WIN
        Yw = Yt[:, :nw * WIN].reshape(Yt.shape[0], nw, WIN).transpose(1, 0, 2).reshape(nw, -1)   # windows x (n*WIN)
        pred = Yw[:, obs] @ K                                                                    # windows x (|O|*WIN)
        truth = Yw[:, np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])]
        errs.append(float(np.sum((truth - pred) ** 2) / np.sum(truth ** 2)))
    return float(np.median(errs))


def main(axis_name: str) -> None:
    OUT.mkdir(exist_ok=True)
    ax = {"y_lateral": 0, "z_vertical": 1}[axis_name]
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    train = [Y[r, :, ax] for r in tr]; test = [Y[r, :, ax][:, :3584] for r in te]
    pats = {"nina_real": NINA, "one_side_east": ONESIDE}
    rnd = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"]
    pats["random_0"] = rnd[0]["lost"]
    Cj = lagged_cov(train, WIN // 2); J = joint_cov(Cj, WIN // 2, n, WIN)
    res = {}; t0 = time.time()
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); sc = Scorer(J, O)
        res[pname] = {}
        for q in (0.25, 0.1):
            m = max(1, int(round(q * WIN))); rng = np.random.default_rng(11)
            rows = {}
            r, obs, K = sc.rcs(burst_mask(n, A, m, np.zeros(len(A), int))); rows["burst_sync"] = (r, realised(test, None, obs, K, O))
            st = []
            for _ in range(5):
                r, obs, K = sc.rcs(burst_mask(n, A, m, rng.integers(WIN, size=len(A)))); st.append((r, realised(test, None, obs, K, O)))
            rows["burst_stag"] = tuple(np.median(np.array(st), axis=0))
            ph, _ = opt_phases(sc, n, A, m, rng)
            r, obs, K = sc.rcs(burst_mask(n, A, m, ph)); rows["burst_opt"] = (r, realised(test, None, obs, K, O))
            gm = greedy_slots(J, O, A, n, m * len(A))
            r, obs, K = sc.rcs(gm); rows["slots_greedy"] = (r, realised(test, None, obs, K, O))
            rows["slots_greedy_rates"] = [float(x) for x in gm[A].mean(axis=1)]
            res[pname][f"q{q}"] = {k: (list(map(float, v)) if k != "slots_greedy_rates" else v) for k, v in rows.items()}
            print(f"[{axis_name} {time.time() - t0:5.0f}s] {pname:13s} q={q:<4} " + "  ".join(
                f"{k}: r_cs={v[0]:.4f} nmse={v[1]:.4f}" for k, v in rows.items() if k != "slots_greedy_rates")
                + f"  | greedy node rates min/max = {min(rows['slots_greedy_rates']):.2f}/{max(rows['slots_greedy_rates']):.2f}", flush=True)
            json.dump(res, open(OUT / f"design_{axis_name}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
