"""Feasibility stress-test for companion paper A (part-time compressive virtual sensing, Hardanger 2 Hz).

Same setting as code/compressive_virtual_sensing.py (WIN = 64, LFIR = 16, train = healthy non-storm records,
test = StormOle + StormUrd), but asks the questions a reviewer will ask:
  1. Are the 16.5x wins just weak baselines?  Add
       seq_gauss_fir   : same correlation prior, but sequential (per-node temporal Gaussian, then clean FIR)
       interp_fir_rt   : interpolation, then FIR *retrained* on interpolated training data (learned two-stage)
       somp_fir        : joint-sparse CS (shared DCT support across surviving nodes, DCS/JSM-2), then FIR
       gauss_spatial   : conditional Gaussian per time step, lag-0 covariance only (no temporal info)
  2. Is random per-sample sampling the only scheme where the idea works?  Add duty-cycled sampling:
       burst_stag      : each node records a contiguous block of q*64 samples every 64, random phase per node
       burst_sync      : same, all nodes in phase (the naive duty cycle)
  3. Does r_cs rank sampling schemes a priori (design use), not only the estimator's own error?
All methods share masks and are scored on the same samples [LFIR, T - LFIR) of the lost nodes.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.fft import dct
from scipy.linalg import toeplitz

MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import LAM, fir_from_cov, lagged, lagged_cov  # noqa: E402
from recoverability_core import build_patterns_generic  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
NINA = [0, 1, 3, 4, 14, 15, 18, 19]
ONESIDE = [0, 3, 5, 7, 9, 11, 13, 14]
WIN, LFIR = 64, 16
QS = (0.5, 0.25, 0.1)
SCHEMES = ("random", "burst_stag", "burst_sync")
METHODS = ("gauss_joint", "gauss_spatial", "seq_gauss_fir", "interp_fir", "interp_fir_rt", "cs_dct_fir", "somp_fir")


def joint_cov(C, L, n, win):
    J = np.zeros((n * win, n * win))
    for a in range(win):
        for b in range(win):
            J[a::win, b::win] = C[(b - a) + 2 * L]
    return J


def make_mask(n, T, A, q, scheme, rng):
    keep = np.zeros((n, T), bool)
    if scheme == "random":
        keep[A] = rng.random((len(A), T)) < q
        for a in A:                                   # at least 4 samples per window (as in the original)
            for w in range(0, T, WIN):
                if keep[a, w:w + WIN].sum() < 4:
                    keep[a, w + rng.choice(WIN, 4, replace=False)] = True
    else:
        m = max(4, int(round(q * WIN)))
        phase0 = rng.integers(WIN)
        t = np.arange(T)
        for a in A:
            ph = rng.integers(WIN) if scheme == "burst_stag" else phase0
            keep[a] = ((t - ph) % WIN) < m
    return keep


def omp(y, idx, D, k):
    A = D[idx]; nrm = np.linalg.norm(A, axis=0); r = y.copy(); sup = []
    for _ in range(k):
        s = np.abs(A.T @ r) / np.where(nrm > 0, nrm, np.inf); s[sup] = -1; sup.append(int(np.argmax(s)))
        c, *_ = np.linalg.lstsq(A[:, sup], y, rcond=None); r = y - A[:, sup] @ c
    return D[:, sup] @ c


def somp(ys, idxs, D, k):
    """Joint-sparse greedy pursuit with node-specific sampling sets (shared support, per-node coefficients)."""
    As = [D[i] for i in idxs]; nrms = [np.linalg.norm(A, axis=0) for A in As]; rs = [y.copy() for y in ys]; sup = []
    for _ in range(k):
        s = sum((A.T @ r) ** 2 / np.where(nr > 0, nr, np.inf) ** 2 for A, r, nr in zip(As, rs, nrms))
        s[sup] = -1; sup.append(int(np.argmax(s)))
        out = []
        for A, y, j in zip(As, ys, range(len(ys))):
            c, *_ = np.linalg.lstsq(A[:, sup], y, rcond=None); rs[j] = y - A[:, sup] @ c; out.append(c)
    return [D[:, sup] @ c for c in out]


def interp_rows(Y, keep, A):
    Yr = Y.copy(); t = np.arange(Y.shape[1])
    for a in A:
        ik = np.flatnonzero(keep[a]); Yr[a] = np.interp(t, ik, Y[a, ik])
    return Yr


def fir_apply(Yr, A, W):
    return (lagged(Yr[A], LFIR) @ W).T                 # (|O|, T - 2L)


def nmse(true, pred):
    return float(np.sum((true - pred) ** 2) / np.sum(true ** 2))


def main(axis_name: str, n_test: int | None, n_train_rt: int) -> None:
    OUT.mkdir(exist_ok=True)
    ax = {"y_lateral": 0, "z_vertical": 1}[axis_name]
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    if n_test:
        te = te[np.linspace(0, len(te) - 1, n_test).astype(int)]
    pats = {"nina_real": NINA, "one_side_east": ONESIDE}
    rnd = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"]
    for i in range(3):
        pats[f"random_{i}"] = rnd[i]["lost"]

    train = [Y[r, :, ax] for r in tr]; test = [Y[r, :, ax][:, :3584] for r in te]
    T = 3584
    Lj = WIN // 2
    Cj = lagged_cov(train, Lj); J = joint_cov(Cj, Lj, n, WIN)
    Cf = lagged_cov(train, LFIR)
    C0 = Cf[2 * LFIR]
    D = dct(np.eye(4 * WIN), axis=0, norm="ortho")[:WIN]
    rt_rng = np.random.default_rng(77); rt_idx = rt_rng.choice(len(train), size=min(n_train_rt, len(train)), replace=False)
    train_rt = [train[i][:, :3584] for i in rt_idx]

    res = {}
    t0 = time.time()
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost])
        Wf, rlag = fir_from_cov(Cf, LFIR, A, O)
        lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
        Jll_tr = np.trace(J[np.ix_(lost_idx, lost_idx)])
        Rt = {a: toeplitz(Cj[2 * Lj: 2 * Lj + WIN, a, a]) for a in A}     # per-node temporal autocovariance (64 x 64)
        res[pname] = {"r_lag_full": rlag}
        for scheme in SCHEMES:
            for q in QS:
                rng = np.random.default_rng(hash((pname, scheme, q, ax)) % 2**32)
                # --- retrain FIR on interpolated, masked training records (learned two-stage baseline)
                d = len(A) * (2 * LFIR + 1); XtX = np.zeros((d, d)); XtY = np.zeros((d, len(O)))
                for Ytr in train_rt:
                    k_tr = make_mask(n, Ytr.shape[1], A, q, scheme, rng)
                    X = lagged(interp_rows(Ytr, k_tr, A)[A], LFIR); Yo = Ytr[O][:, LFIR: Ytr.shape[1] - LFIR].T
                    XtX += X.T @ X; XtY += X.T @ Yo
                W_rt = np.linalg.solve(XtX + LAM * np.trace(XtX) / d * np.eye(d), XtY)

                e = {m: [] for m in METHODS}; rcs = []; surv = {"seq_gauss": [], "cs_dct": [], "somp": [], "interp": []}
                for Yt in test:
                    keep = make_mask(n, T, A, q, scheme, rng)
                    truth = Yt[O][:, LFIR: T - LFIR]
                    # gauss_joint + r_cs (all windows)
                    pg = np.zeros((len(O), T)); rw = []
                    for w in range(0, T, WIN):
                        obs = np.flatnonzero(keep[:, w:w + WIN].reshape(-1))
                        Soo = J[np.ix_(obs, obs)] + 1e-6 * np.trace(J) / J.shape[0] * np.eye(len(obs))
                        K = np.linalg.solve(Soo, J[np.ix_(obs, lost_idx)])
                        pg[:, w:w + WIN] = (K.T @ Yt[:, w:w + WIN].reshape(-1)[obs]).reshape(len(O), WIN)
                        rw.append(1.0 - np.einsum("ij,ij->", J[np.ix_(obs, lost_idx)], K) / Jll_tr)
                    e["gauss_joint"].append(nmse(truth, pg[:, LFIR: T - LFIR])); rcs.append(float(np.mean(rw)))
                    # gauss_spatial: per time step, lag-0 conditional Gaussian on the surviving nodes observed at t
                    ps = np.zeros((len(O), T)); cache = {}
                    for t in range(T):
                        ob = A[keep[A, t]]
                        if len(ob) == 0:
                            continue
                        key = ob.tobytes()
                        if key not in cache:
                            cache[key] = np.linalg.solve(C0[np.ix_(ob, ob)] + 1e-6 * np.trace(C0) / n * np.eye(len(ob)), C0[np.ix_(ob, O)])
                        ps[:, t] = cache[key].T @ Yt[ob, t]
                    e["gauss_spatial"].append(nmse(truth, ps[:, LFIR: T - LFIR]))
                    # sequential reconstructions of the surviving nodes, then FIR (clean-trained)
                    Ysg = Yt.copy(); Ycs = Yt.copy(); Ysp = Yt.copy(); Yli = interp_rows(Yt, keep, A)
                    for w in range(0, T, WIN):
                        iks = [np.flatnonzero(keep[a, w:w + WIN]) for a in A]
                        for a, ik in zip(A, iks):
                            R = Rt[a]
                            Ysg[a, w:w + WIN] = R[:, ik] @ np.linalg.solve(R[np.ix_(ik, ik)] + 1e-6 * R[0, 0] * np.eye(len(ik)), Yt[a, w + ik])
                            Ycs[a, w:w + WIN] = omp(Yt[a, w + ik], ik, D, min(8, max(1, len(ik) // 2)))
                        kj = min(8, max(1, min(len(ik) for ik in iks) // 2))
                        for a, rec in zip(A, somp([Yt[a, w + ik] for a, ik in zip(A, iks)], iks, D, kj)):
                            Ysp[a, w:w + WIN] = rec
                    for key, Yr in (("seq_gauss", Ysg), ("cs_dct", Ycs), ("somp", Ysp), ("interp", Yli)):
                        surv[key].append(nmse(Yt[A], Yr[A]))
                    e["seq_gauss_fir"].append(nmse(truth, fir_apply(Ysg, A, Wf)))
                    e["cs_dct_fir"].append(nmse(truth, fir_apply(Ycs, A, Wf)))
                    e["somp_fir"].append(nmse(truth, fir_apply(Ysp, A, Wf)))
                    e["interp_fir"].append(nmse(truth, fir_apply(Yli, A, Wf)))
                    e["interp_fir_rt"].append(nmse(truth, fir_apply(Yli, A, W_rt)))
                row = {m: float(np.median(v)) for m, v in e.items()}
                row["r_cs"] = float(np.median(rcs))
                row["surviving_nmse"] = {k: float(np.median(v)) for k, v in surv.items()}
                row["per_record"] = {"gauss_joint": [float(x) for x in e["gauss_joint"]], "r_cs": rcs}
                res[pname][f"{scheme}_q{q}"] = row
                best_other = min((m for m in METHODS if m != "gauss_joint"), key=lambda m: row[m])
                print(f"[{axis_name} {time.time() - t0:6.0f}s] {pname:13s} {scheme:10s} q={q:<4} r_cs={row['r_cs']:.4f} "
                      + " ".join(f"{m}={row[m]:.4f}" for m in METHODS)
                      + f" | best_other={best_other} ratio={row[best_other] / row['gauss_joint']:.2f}", flush=True)
                json.dump(res, open(OUT / f"feasibility_{axis_name}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "all" else None,
         int(sys.argv[3]) if len(sys.argv) > 3 else 60)
