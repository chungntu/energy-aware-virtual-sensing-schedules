"""Hybrid CS-DCT + joint Gaussian on HBTA (step after the nugget CV, see FEASIBILITY_TEST.md section 8).

Motivation (section 7.2): with an honestly chosen nugget, per-node CS-DCT + FIR is slightly better for scattered losses
(it completes the surviving nodes well on the narrow-band sweep) while the joint Gaussian is better for clustered losses
(long temporal context).  The hybrid uses both:
  1. CS-DCT (OMP, 4x overcomplete DCT, window 512, up to 32 atoms) fills the missing samples of every surviving node,
     with exactly the masks of hbta_joint_test.py (rng = default_rng(int(q*1000)), same segment order).
  2. Label-free self-validation: per node and 512-window, 10 % of the OBSERVED samples are hidden, OMP is refitted on the
     rest and the error on the hidden samples gives the node's CS error variance eps_a (absolute units).  Uses only data
     available at run time; nothing from the lost nodes.
  3. Methods scored on the lost nodes (all on the same samples [32, T-32)):
       cs_fir8          : OMP output everywhere (also at observed samples) + FIR L=8 on clean covariance
                          (= the stored cs_dct_fir; sanity check)
       cs_fir8_fill     : true values at observed samples, CS only at missing ones, same FIR
       cs_fir8_nz       : fill + FIR designed with input noise (1-q)*eps_a on each surviving node
       cs_fir32 / _nz   : fill + FIR with L = 32 (temporal context comparable to the joint Gaussian), without / with noise
       gj               : joint Gaussian on the observed samples only, fixed nugget 3e-4 (group-CV value, section 7)
       hybrid           : joint Gaussian on ALL surviving samples, observed ones with nugget 3e-4 and CS-filled ones with
                          nugget 3e-4 + eps_a (heteroscedastic); sliding window 64, hop 32, centre kept
Usage: python hybrid_hbta.py prep                 (cache the 15 test segments)
       python hybrid_hbta.py job <q> <segment>    (one (q, segment) -> results/hybrid_parts/)
       python hybrid_hbta.py combine
"""
from __future__ import annotations

import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
from scipy.fft import dct
from scipy.linalg import cho_factor, cho_solve

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import LAM, fir_from_cov, lagged  # noqa: E402

WIN, HOP, WCS, KMAX, CHUNK, N_TEST = 64, 32, 512, 32, 8192, 5
NU_OBS = 3e-4                       # group-CV nugget for HBTA (section 7.1)
EDGE = 32                           # scoring range [EDGE, T - EDGE) for every method
ENERGETIC = [1, 2, 4, 7, 8, 10, 13, 14]     # segments with E/E0 >= 0.05 (hbta_joint_q*_nug0.01.json, energy_ratio)


def seed(*parts) -> int:
    return zlib.crc32("|".join(map(str, parts)).encode())


def joint_cov(C, n):
    L = WIN // 2
    J = np.zeros((n * WIN, n * WIN))
    for a in range(WIN):
        for b in range(WIN):
            J[a::WIN, b::WIN] = C[(b - a) + 2 * L]
    return J


def omp(y, A_obs, D, k):                       # identical to hbta_joint_test.omp
    nrm = np.linalg.norm(A_obs, axis=0); r = y.copy(); sup = []; c = np.zeros(0)
    for _ in range(k):
        s = np.abs(A_obs.T @ r) / np.where(nrm > 0, nrm, np.inf); s[sup] = -1; sup.append(int(np.argmax(s)))
        c, *_ = np.linalg.lstsq(A_obs[:, sup], y, rcond=None); r = y - A_obs[:, sup] @ c
        if np.linalg.norm(r) < 1e-3 * np.linalg.norm(y):
            break
    return D[:, sup] @ c


def fir_design(C, off, Lf, A, O, in_noise):
    """Two-sided FIR (lags -Lf..Lf) from lagged covariances C[tau + off]; in_noise = white input-noise variance per node."""
    m, taus = len(A), list(range(-Lf, Lf + 1)); d = m * len(taus)
    XtX = np.zeros((d, d)); XtY = np.zeros((d, len(O)))
    for a, tau in enumerate(taus):
        for b, sig in enumerate(taus):
            XtX[a * m:(a + 1) * m, b * m:(b + 1) * m] = C[(sig - tau) + off][np.ix_(A, A)]
        XtY[a * m:(a + 1) * m] = C[(-tau) + off][np.ix_(A, O)]
    XtX += np.diag(np.tile(in_noise, len(taus)))
    return np.linalg.solve(XtX + LAM * np.trace(XtX) / d * np.eye(d), XtY)


def fir_predict(Y, A, W, Lf, T):
    out = np.zeros((W.shape[1], T)); out[:, Lf:T - Lf] = (lagged(Y[A], Lf) @ W).T
    return out


def sliding(J, Yvals, A_idx, lost_idx, noise_fn, T, nO):
    """Sliding-window conditional mean of the lost samples given the entries A_idx (node-major) with diagonal noise_fn(w)."""
    pred = np.zeros((nO, T)); wsum = np.zeros(T); lo, hi = (WIN - HOP) // 2, (WIN + HOP) // 2
    starts = list(range(0, T - WIN + 1, HOP))
    for k, w in enumerate(starts):
        idx, vals, noise = noise_fn(w)
        alpha = cho_solve(cho_factor(J[np.ix_(idx, idx)] + np.diag(noise)), vals)
        p = (J[np.ix_(lost_idx, idx)] @ alpha).reshape(nO, WIN)
        a0 = 0 if k == 0 else lo; a1 = WIN if k == len(starts) - 1 else hi
        pred[:, w + a0:w + a1] += p[:, a0:a1]; wsum[w + a0:w + a1] += 1
    return pred / np.maximum(wsum, 1)


def nmse(t, p):
    return float(np.sum((t - p) ** 2) / np.sum(t ** 2))


def prep():
    import run_hbta
    from cv_nugget import hbta_patterns
    xyz, names, recs = run_hbta.load("z")
    test = [r for r in recs if r["state"] != "UDS"][:N_TEST]
    segs, info = [], []
    for r in test:
        T0 = r["Y"].shape[1]
        for s0 in (0, (T0 - CHUNK) // 2, T0 - CHUNK):
            segs.append(r["Y"][:, s0:s0 + CHUNK]); info.append(f"{r['name']}@{s0}")
    pats = np.empty(1, dtype=object); pats[0] = hbta_patterns(xyz, names)
    np.savez(RES / "hbta_test_segments.npz", segs=np.array(segs), info=np.array(info), pats=pats)
    print("cached", len(segs), "segments")


def job(q: float, si: int) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_test_segments.npz", allow_pickle=True)
    Yt = z["segs"][si].astype(float); info = str(z["info"][si]); pats = z["pats"][0]
    n, T = Yt.shape
    rng = np.random.default_rng(int(q * 1000))
    for _ in range(si + 1):                                   # reproduce the stored mask sequence
        keep = rng.random((n, T)) < q
    cov = np.load(RES / "hbta_cov_cache.npz"); Cj, Cf = cov["Cj"], cov["Cf"]
    J = joint_cov(Cj, n); s = np.trace(J) / J.shape[0]
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    # 1-2. CS fill of every node + label-free self-validation of the CS error
    Ycs = Yt.copy(); eps = np.zeros(n)
    for a in range(n):
        se, cnt = 0.0, 0
        hv = np.random.default_rng(seed("selfval", q, si, a))
        for w in range(0, T, WCS):
            ik = np.flatnonzero(keep[a, w:w + WCS])
            if len(ik) < 4:
                continue
            Ycs[a, w:w + WCS] = omp(Yt[a, w + ik], D[ik], D, min(KMAX, len(ik) // 2))
            h = hv.choice(len(ik), size=max(1, int(round(0.1 * len(ik)))), replace=False)
            fit = np.setdiff1d(np.arange(len(ik)), h)
            rec = omp(Yt[a, w + ik[fit]], D[ik[fit]], D, min(KMAX, len(fit) // 2))
            se += float(np.sum((rec[ik[h]] - Yt[a, w + ik[h]]) ** 2)); cnt += len(h)
        eps[a] = se / max(cnt, 1)
    Yfill = np.where(keep, Yt, Ycs)                           # true values where observed, CS only where missing
    true_miss_err = np.array([np.mean((Ycs[a] - Yt[a])[~keep[a]] ** 2) for a in range(n)])   # diagnostic only
    print(f"[q={q} seg {si}] CS fill + self-validation done ({time.time() - t0:.0f}s); median eps/var = "
          f"{np.median(eps / Yt.var(axis=1)):.3f}, true missing-sample err/var = {np.median(true_miss_err / Yt.var(axis=1)):.3f}", flush=True)
    out = dict(q=q, segment=si, info=info, eps_rel=(eps / Yt.var(axis=1)).tolist(), true_err_rel=(true_miss_err / Yt.var(axis=1)).tolist(), patterns={})
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost])
        truth = Yt[O][:, EDGE:T - EDGE]
        lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
        r = {}
        # sanity: the stored cs_dct_fir used FIR L=8 from Cf and scored on [8, T-8)
        W8 = fir_from_cov(Cf, 8, A, O)[0]
        p8 = fir_predict(Ycs, A, W8, 8, T)
        r["cs_fir8_range8"] = nmse(Yt[O][:, 8:T - 8], p8[:, 8:T - 8])
        r["cs_fir8"] = nmse(truth, p8[:, EDGE:T - EDGE])
        r["cs_fir8_fill"] = nmse(truth, fir_predict(Yfill, A, W8, 8, T)[:, EDGE:T - EDGE])
        in_nz = (1 - q) * eps[A]
        r["cs_fir8_nz"] = nmse(truth, fir_predict(Yfill, A, fir_design(Cf, 16, 8, A, O, in_nz), 8, T)[:, EDGE:T - EDGE])
        r["cs_fir32"] = nmse(truth, fir_predict(Yfill, A, fir_design(Cj, 64, 32, A, O, np.zeros(len(A))), 32, T)[:, EDGE:T - EDGE])
        r["cs_fir32_nz"] = nmse(truth, fir_predict(Yfill, A, fir_design(Cj, 64, 32, A, O, in_nz), 32, T)[:, EDGE:T - EDGE])

        def gj_fn(w):
            m = np.zeros((n, WIN), bool); m[A] = keep[A, w:w + WIN]
            idx = np.flatnonzero(m.reshape(-1))
            return idx, Yt[:, w:w + WIN].reshape(-1)[idx], np.full(len(idx), NU_OBS * s)
        r["gj"] = nmse(truth, sliding(J, None, None, lost_idx, gj_fn, T, len(O))[:, EDGE:T - EDGE])

        # hybrid: every surviving entry is an observation; the index set is fixed, so J_AA and J_lA are extracted once
        idxA = np.concatenate([np.arange(a * WIN, (a + 1) * WIN) for a in A])
        JAA = J[np.ix_(idxA, idxA)]; JlA = J[np.ix_(lost_idx, idxA)]
        epsA = np.repeat(eps[A], WIN)
        pred = np.zeros((len(O), T)); wsum = np.zeros(T); lo, hi = (WIN - HOP) // 2, (WIN + HOP) // 2
        starts = list(range(0, T - WIN + 1, HOP))
        for k, w in enumerate(starts):
            filled = ~keep[A, w:w + WIN].reshape(-1)
            M = JAA.copy(); M[np.diag_indices_from(M)] += NU_OBS * s + filled * epsA
            alpha = cho_solve(cho_factor(M, overwrite_a=True), Yfill[A, w:w + WIN].reshape(-1))
            p = (JlA @ alpha).reshape(len(O), WIN)
            a0 = 0 if k == 0 else lo; a1 = WIN if k == len(starts) - 1 else hi
            pred[:, w + a0:w + a1] += p[:, a0:a1]; wsum[w + a0:w + a1] += 1
        r["hybrid"] = nmse(truth, (pred / np.maximum(wsum, 1))[:, EDGE:T - EDGE])
        out["patterns"][pname] = r
        print(f"[q={q} seg {si} {time.time() - t0:5.0f}s] {pname}: " + " ".join(f"{k}={v:.4f}" for k, v in r.items()), flush=True)
    (RES / "hybrid_parts").mkdir(exist_ok=True)
    json.dump(out, open(RES / "hybrid_parts" / f"q{q}_s{si}.json", "w"), indent=1)


def combine() -> None:
    lines = []
    keys = ("cs_fir8", "cs_fir8_fill", "cs_fir8_nz", "cs_fir32", "cs_fir32_nz", "gj", "hybrid")
    summary = {}
    for q in (0.25, 0.5):
        stored = json.load(open(RES / f"hbta_joint_q{q}_nug0.01.json"))
        parts = [json.load(open(RES / "hybrid_parts" / f"q{q}_s{si}.json")) for si in ENERGETIC if (RES / "hybrid_parts" / f"q{q}_s{si}.json").exists()]
        if not parts:
            continue
        sanity = max(abs(p["patterns"][pn]["cs_fir8_range8"] - stored["raw"][pn]["cs_dct_fir"][p["segment"]]) for p in parts for pn in p["patterns"])
        lines.append(f"\n**q = {q}** ({len(parts)} energetic segments; max |cs_fir8 - stored cs_dct_fir| = {sanity:.1e})\n")
        lines.append("| Pattern | " + " | ".join(keys) + " | hybrid < CS-DCT+FIR8 | hybrid < GJ | CS8/hybrid | GJ/hybrid |")
        lines.append("|---|" + "---|" * (len(keys) + 4))
        summary[str(q)] = {}
        for pn in parts[0]["patterns"]:
            v = {k: np.array([p["patterns"][pn][k] for p in parts]) for k in keys}
            med = {k: float(np.median(v[k])) for k in keys}
            row = dict(median=med, hybrid_beats_cs8=int(np.sum(v["hybrid"] < v["cs_fir8"])), hybrid_beats_gj=int(np.sum(v["hybrid"] < v["gj"])),
                       cs8_over_hybrid=float(np.median(v["cs_fir8"] / v["hybrid"])), gj_over_hybrid=float(np.median(v["gj"] / v["hybrid"])),
                       best_single=min(("cs_fir8", "gj"), key=lambda k: med[k]))
            summary[str(q)][pn] = row
            lines.append(f"| {pn} | " + " | ".join(f"{med[k]:.3f}" for k in keys)
                         + f" | {row['hybrid_beats_cs8']}/{len(parts)} | {row['hybrid_beats_gj']}/{len(parts)} | {row['cs8_over_hybrid']:.2f}× | {row['gj_over_hybrid']:.2f}× |")
        er = np.median([np.median(p["eps_rel"]) for p in parts]); tr = np.median([np.median(p["true_err_rel"]) for p in parts])
        lines.append(f"\nSelf-validated CS error (median over nodes, segments) eps/var = {er:.3f}; true missing-sample error/var = {tr:.3f}.")
    txt = "\n".join(lines); print(txt)
    (RES / "hybrid_summary.md").write_text(txt, encoding="utf-8")
    json.dump(summary, open(RES / "hybrid_summary.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        prep()
    elif sys.argv[1] == "job":
        job(float(sys.argv[2]), int(sys.argv[3]))
    else:
        combine()
