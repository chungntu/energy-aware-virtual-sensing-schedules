"""HBTA diagnostic: is the joint Gaussian's poor first segment a regularisation (nugget) problem or prior mismatch?
One vertical-sweep record (DS1 SM_Z), three 8192-sample chunks, random_k18 and deck_row, q = 0.25.
Joint Gaussian with nugget in {1e-6, 1e-4, 1e-3, 1e-2, 3e-2} x mean prior variance; full-sample FIR and CS-DCT + FIR for reference.
Also reports the segment's energy relative to the healthy prior (SNR / stationarity mismatch indicator).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
from scipy.fft import dct
from scipy.linalg import cho_factor, cho_solve

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hbta_joint_test import CHUNK, HOP, KMAX, LFIR, WCS, WJ, joint_cov, nmse, omp  # noqa: E402

MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import fir_from_cov, lagged, lagged_cov  # noqa: E402
from recoverability_core import build_patterns_generic  # noqa: E402
import run_hbta  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
NUGGETS = (1e-6, 1e-4, 1e-3, 1e-2, 3e-2)


def gj(Yt, keep, A, J, n, nug):
    T = Yt.shape[1]; pred = np.zeros_like(Yt); wsum = np.zeros(T)
    jit = nug * np.trace(J) / J.shape[0]
    lo, hi = (WJ - HOP) // 2, (WJ + HOP) // 2
    starts = list(range(0, T - WJ + 1, HOP))
    for k, w in enumerate(starts):
        m = np.zeros((n, WJ), bool); m[A] = keep[A, w:w + WJ]
        obs = np.flatnonzero(m.reshape(-1))
        alpha = cho_solve(cho_factor(J[np.ix_(obs, obs)] + jit * np.eye(len(obs))), Yt[:, w:w + WJ].reshape(-1)[obs])
        p = (J[:, obs] @ alpha).reshape(n, WJ)
        a0 = 0 if k == 0 else lo; a1 = WJ if k == len(starts) - 1 else hi
        pred[:, w + a0:w + a1] += p[:, a0:a1]; wsum[w + a0:w + a1] += 1
    return pred / np.maximum(wsum, 1)


def main() -> None:
    OUT.mkdir(exist_ok=True); t0 = time.time()
    xyz, names, recs = run_hbta.load("z"); n = len(names)
    train = [r["Y"] for r in recs if r["state"] == "UDS"]
    cache = OUT / "hbta_cov_cache.npz"
    if cache.exists():
        z = np.load(cache); Cj, Cf = z["Cj"], z["Cf"]
    else:
        Cj = lagged_cov(train, WJ // 2); Cf = lagged_cov(train, LFIR); np.savez(cache, Cj=Cj, Cf=Cf)
    J = joint_cov(Cj, WJ // 2, n, WJ)
    print(f"ready {time.time() - t0:.0f}s", flush=True)
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    deck = [i for i, s in enumerate(names) if s.startswith("AL")]
    pa = build_patterns_generic(xyz, ks=(18,), n_random=3, rng=np.random.default_rng(5))
    row = [i for i in deck if abs(xyz[i, 1] - np.unique(xyz[deck, 1])[0]) < 1e-6]
    pats = {"random_k18": [p for p in pa if p["family"] == "random_k18"][0]["lost"], "deck_row": row}
    rec = [r for r in recs if r["name"] == "MVS_P1_DS1_SM_Z_01"][0]["Y"]
    prior_var = np.mean(np.diag(Cj[WJ]))
    rng = np.random.default_rng(3)
    T0 = rec.shape[1]
    for s in (0, (T0 - CHUNK) // 2, T0 - CHUNK):
        Yt = rec[:, s:s + CHUNK]; T = CHUNK
        keep = rng.random((n, T)) < 0.25
        Ycs = Yt.copy()
        for a in range(n):
            for w in range(0, T, WCS):
                ik = np.flatnonzero(keep[a, w:w + WCS]); Ycs[a, w:w + WCS] = omp(Yt[a, w + ik], D[ik], D, min(KMAX, len(ik) // 2))
        print(f"-- chunk @{s}: segment variance / healthy prior variance = {np.mean(Yt ** 2) / prior_var:.3f}", flush=True)
        for pname, lost in pats.items():
            O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); Wf = fir_from_cov(Cf, LFIR, A, O)[0]
            truth = Yt[O][:, LFIR:T - LFIR]
            line = f"   {pname:10s} full_fir={nmse(truth, (lagged(Yt[A], LFIR) @ Wf).T):.3f} cs_dct_fir={nmse(truth, (lagged(Ycs[A], LFIR) @ Wf).T):.3f} gj:"
            for nug in NUGGETS:
                line += f" {nug:g}->{nmse(truth, gj(Yt, keep, A, J, n, nug)[O][:, LFIR:T - LFIR]):.3f}"
            print(line + f"  ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
