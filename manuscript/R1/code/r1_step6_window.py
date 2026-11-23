"""R1 step 6 (R2.6): does a longer estimator window improve the reconstruction at the low end of the HBTA band?

The schedule is kept fixed (period 64 samples, q = 0.25, c = 2: the c-aware design and staggered bursts, repeated in
every period); only the estimator window W changes, W in (64, 128, 256) samples = 0.64, 1.28, 2.56 s.  The lagged
covariances are learned from the same 10 undamaged records (lags up to +-(W-1)), nugget 3e-4 as in the paper.
Errors on the 16 damaged P2 test segments (8192 samples), in total and in the bands 0.5-2, 2-10 and 10-40 Hz
(error and truth band-pass filtered with the same zero-phase filter).
Output: R1/results/r1/step6_window.json
"""
from __future__ import annotations

import json
import time

import numpy as np
from scipy.signal import butter, sosfiltfilt

import run_hbta
from burst_design import WIN as W0, Model, burst_mask, joint_cov as joint_cov64
from fir_index import lagged_cov
from period_design import greedy_period
from r1_common import load_hbta
from r1_paths import RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
WINDOWS = (64, 128, 256)
BANDS = {"0.5-2": (0.5, 2.0), "2-10": (2.0, 10.0), "10-40": (10.0, 40.0)}
FS = 100.0


def joint_cov_w(C, n, W):
    L = W // 2; J = np.zeros((n * W, n * W))
    for a in range(W):
        for b in range(W):
            J[a::W, b::W] = C[(b - a) + 2 * L]
    return J


def recon(J, n, W, O, mask64, nug, segs):
    lost = np.concatenate([np.arange(o * W, (o + 1) * W) for o in O])
    mask = np.tile(mask64, (1, W // W0)); obs = np.flatnonzero(mask.reshape(-1))
    jit = nug * np.trace(J) / J.shape[0]
    K = np.linalg.solve(J[np.ix_(obs, obs)] + jit * np.eye(len(obs)), J[np.ix_(obs, lost)])
    out = []
    for Y in segs:
        nw = Y.shape[1] // W
        Yw = Y[:, :nw * W].reshape(n, nw, W).transpose(1, 0, 2).reshape(nw, -1)
        P = Yw[:, obs] @ K
        est = P.reshape(nw, len(O), W).transpose(1, 0, 2).reshape(len(O), nw * W)
        out.append((Y[O, :nw * W], est))
    return out


def errors(pairs):
    res = {"total": float(np.median([np.sum((e - t) ** 2) / np.sum(t ** 2) for t, e in pairs]))}
    for b, (lo, hi) in BANDS.items():
        sos = butter(4, (lo, hi), btype="bandpass", fs=FS, output="sos")
        v = []
        for t, e in pairs:
            tb = sosfiltfilt(sos, t, axis=1); eb = sosfiltfilt(sos, e - t, axis=1)
            v.append(np.sum(eb ** 2) / np.sum(tb ** 2))
        res[b] = float(np.median(v))
    return res


def main():
    t0 = time.time()
    D = load_hbta(); n = D["n"]
    _, _, recs = run_hbta.load("z"); train = [r["Y"] for r in recs if r["state"] == "UDS"]
    C = {W: lagged_cov(train, W // 2) for W in WINDOWS}
    print(f"covariances {time.time() - t0:.0f}s; check W=64 against the paper cache:",
          float(np.max(np.abs(C[64] - np.load(RES / "hbta_cov_cache.npz")["Cj"]))), flush=True)
    J64 = joint_cov64(C[64], n); q, c = 0.25, 2; m = int(round(q * W0)); res = {}
    scheds = {}
    for p, lost in D["pats"].items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J64, O, 3e-4); model.O = O
        rng = np.random.default_rng(11)
        scheds[p] = {"design": greedy_period(model, n, A, c, len(A) * (m + c), W0),
                     **{f"stag{k}": burst_mask(n, {a: (int(rng.integers(W0)), m) for a in A}) for k in range(3)}}
    for W in WINDOWS:
        J = J64 if W == 64 else joint_cov_w(C[W], n, W)
        for p, lost in D["pats"].items():
            O = np.array(lost)
            for lab in ("NM", "SM"):
                for sname, M in scheds[p].items():
                    res[f"{W}|{p}|{lab}|{sname}"] = errors(recon(J, n, W, O, M, 3e-4, D["test"][lab]))
            print(f"[W={W} {p} {time.time() - t0:.0f}s] design NM {res[f'{W}|{p}|NM|design']}", flush=True)
        del J
    json.dump(res, open(OUT / "step6_window.json", "w"), indent=1)
    print("\n| W | excitation | schedule | total | 0.5-2 Hz | 2-10 Hz | 10-40 Hz |")
    for W in WINDOWS:
        for lab in ("NM", "SM"):
            for sname in ("design", "stag"):
                keys = [k for k in res if k.startswith(f"{W}|") and f"|{lab}|" in k and k.split("|")[3].startswith(sname)]
                row = {b: np.median([res[k][b] for k in keys]) for b in ("total", *BANDS)}
                print(f"| {W} | {lab} | {sname} | " + " | ".join(f"{row[b]:.4f}" for b in ("total", *BANDS)) + " |")


if __name__ == "__main__":
    main()
