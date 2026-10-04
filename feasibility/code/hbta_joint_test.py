"""Decisive test for the 'crossover' message of companion paper A on HBTA (100 Hz, sine sweep, vertical, 58 nodes).

The earlier HBTA result (report 15b) compared per-node CS-DCT (window 512) with a per-node *temporal-only*
Gaussian, because the joint 58 x 512 Gaussian was too large.  The question that decides the paper's message:
does the joint space x time Gaussian (window 64, sliding with hop 32, centre kept; 58 x 64 = 3712 dims)
beat per-node CS-DCT + FIR on the lost nodes?

Test segments: three 8192-sample chunks (start / middle / end of the sweep) of the same 5 damaged sweep records
used in 15b; random per-sample masks q in (0.5, 0.25), shared by all methods; same four outage patterns.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.fft import dct
from scipy.linalg import cho_factor, cho_solve

MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import fir_from_cov, lagged, lagged_cov  # noqa: E402
from recoverability_core import build_patterns_generic  # noqa: E402
import run_hbta  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
WCS, KMAX, LFIR = 512, 32, 8          # CS-DCT window / atoms, FIR half-length (as in 15b)
WJ, HOP = 64, 32                      # joint Gaussian window and hop (centre HOP samples kept)
CHUNK, N_TEST = 8192, 5


def joint_cov(C, L, n, win):
    J = np.zeros((n * win, n * win))
    for a in range(win):
        for b in range(win):
            J[a::win, b::win] = C[(b - a) + 2 * L]
    return J


def omp(y, A_obs, D, k):
    nrm = np.linalg.norm(A_obs, axis=0); r = y.copy(); sup = []; c = np.zeros(0)
    for _ in range(k):
        s = np.abs(A_obs.T @ r) / np.where(nrm > 0, nrm, np.inf); s[sup] = -1; sup.append(int(np.argmax(s)))
        c, *_ = np.linalg.lstsq(A_obs[:, sup], y, rcond=None); r = y - A_obs[:, sup] @ c
        if np.linalg.norm(r) < 1e-3 * np.linalg.norm(y):
            break
    return D[:, sup] @ c


def gauss_joint(Yt, keep, A, J, n, with_rcs, O, nugget=1e-6):
    """Sliding-window conditional mean of every node from the observed entries of the surviving nodes."""
    T = Yt.shape[1]; pred = np.zeros_like(Yt); wsum = np.zeros(T); rcs = []
    jitter = nugget * np.trace(J) / J.shape[0]
    lost_idx = np.concatenate([np.arange(o * WJ, (o + 1) * WJ) for o in O])
    lo, hi = (WJ - HOP) // 2, (WJ + HOP) // 2
    starts = list(range(0, T - WJ + 1, HOP))
    for k, w in enumerate(starts):
        m = np.zeros((n, WJ), bool); m[A] = keep[A, w:w + WJ]
        obs = np.flatnonzero(m.reshape(-1))
        cf = cho_factor(J[np.ix_(obs, obs)] + jitter * np.eye(len(obs)))
        alpha = cho_solve(cf, Yt[:, w:w + WJ].reshape(-1)[obs])
        p = (J[:, obs] @ alpha).reshape(n, WJ)
        a0 = 0 if k == 0 else lo; a1 = WJ if k == len(starts) - 1 else hi
        pred[:, w + a0:w + a1] += p[:, a0:a1]; wsum[w + a0:w + a1] += 1
        if with_rcs and k % 8 == 0:
            Jol = J[np.ix_(obs, lost_idx)]
            rcs.append(1.0 - np.einsum("ij,ij->", Jol, cho_solve(cf, Jol)) / np.trace(J[np.ix_(lost_idx, lost_idx)]))
    return pred / np.maximum(wsum, 1), (float(np.mean(rcs)) if rcs else None)


def nmse(t, p):
    return float(np.sum((t - p) ** 2) / np.sum(t ** 2))


def main(q: float, nugget: float) -> None:
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(int(q * 1000))
    xyz, names, recs = run_hbta.load("z"); n = len(names)
    train = [r["Y"] for r in recs if r["state"] == "UDS"]
    test_recs = [r for r in recs if r["state"] != "UDS"][:N_TEST]
    print("test:", [r["name"] for r in test_recs], flush=True)
    segs = []
    for r in test_recs:
        T = r["Y"].shape[1]
        for s in (0, (T - CHUNK) // 2, T - CHUNK):
            segs.append((r["name"], s, r["Y"][:, s:s + CHUNK]))
    t0 = time.time()
    cache = OUT / "hbta_cov_cache.npz"
    if cache.exists():
        z = np.load(cache); Cj, Cf = z["Cj"], z["Cf"]
    else:
        Cj = lagged_cov(train, WJ // 2); Cf = lagged_cov(train, LFIR); np.savez(cache, Cj=Cj, Cf=Cf)
    J = joint_cov(Cj, WJ // 2, n, WJ); prior_var = float(np.mean(np.diag(Cj[WJ])))
    print(f"covariances ready ({time.time() - t0:.0f} s)", flush=True)
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    deck = [i for i, s in enumerate(names) if s.startswith("AL")]
    pa = build_patterns_generic(xyz, ks=(18,), n_random=3, rng=np.random.default_rng(5))
    wall = [i for i, s in enumerate(names) if s.startswith("AG") and xyz[i, 1] > 0]
    row = [i for i in deck if abs(xyz[i, 1] - np.unique(xyz[deck, 1])[0]) < 1e-6]
    pats = {"random_k18": [p for p in pa if p["family"] == "random_k18"][0]["lost"], "blob_k18": [p for p in pa if p["family"] == "blob_k18"][0]["lost"],
            "side_wall": wall, "deck_row": row}
    Wd = {}
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); Wd[pname] = (O, A, fir_from_cov(Cf, LFIR, A, O)[0])
    err = {p: {k: [] for k in ("full_fir", "cs_dct_fir", "gauss_joint", "r_cs")} for p in pats}
    energy = []
    surv = {p: {k: [] for k in ("cs_dct", "gauss_joint")} for p in pats}
    for si, (rname, s0, Yt) in enumerate(segs):
        T = Yt.shape[1]
        keep = rng.random((n, T)) < q
        energy.append(float(np.mean(Yt ** 2) / prior_var))
        Ycs = Yt.copy()
        for a in range(n):                                   # per-node CS-DCT, shared by all patterns
            for w in range(0, T, WCS):
                ik = np.flatnonzero(keep[a, w:w + WCS])
                if len(ik) >= 4:
                    Ycs[a, w:w + WCS] = omp(Yt[a, w + ik], D[ik], D, min(KMAX, len(ik) // 2))
        for pname, (O, A, Wf) in Wd.items():
            truth = Yt[O][:, LFIR:T - LFIR]
            err[pname]["full_fir"].append(nmse(truth, (lagged(Yt[A], LFIR) @ Wf).T))
            err[pname]["cs_dct_fir"].append(nmse(truth, (lagged(Ycs[A], LFIR) @ Wf).T))
            pg, rcs = gauss_joint(Yt, keep, A, J, n, True, O, nugget)
            err[pname]["gauss_joint"].append(nmse(truth, pg[O][:, LFIR:T - LFIR])); err[pname]["r_cs"].append(rcs)
            mis = ~keep[A]
            surv[pname]["cs_dct"].append(float(np.sum((Ycs[A] - Yt[A])[mis] ** 2) / np.sum(Yt[A][mis] ** 2)))
            surv[pname]["gauss_joint"].append(float(np.sum((pg[A] - Yt[A])[mis] ** 2) / np.sum(Yt[A][mis] ** 2)))
        print(f"[q={q} nug={nugget:g} {time.time() - t0:5.0f}s] seg {si + 1}/{len(segs)} {rname} @{s0} E/E0={energy[-1]:.3f}: "
              + " | ".join(f"{p}: full={err[p]['full_fir'][-1]:.3f} cs={err[p]['cs_dct_fir'][-1]:.3f} gj={err[p]['gauss_joint'][-1]:.3f}" for p in pats), flush=True)
        res = {p: {k: float(np.median(v)) for k, v in d.items()} | {"surv_missing_nmse": {k: float(np.median(v)) for k, v in surv[p].items()}}
               for p, d in err.items()}
        json.dump(dict(q=q, nugget=nugget, energy_ratio=energy, segments=[(r, int(s)) for r, s, _ in segs[:si + 1]], median=res, raw=err, surv=surv), open(OUT / f"hbta_joint_q{q}_nug{nugget:g}.json", "w"), indent=1)
    print("== medians", flush=True)
    for p, d in res.items():
        print(f"   {p:11s} " + " ".join(f"{k}={v if isinstance(v, dict) else round(v, 4)}" for k, v in d.items()), flush=True)


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 1e-6)
