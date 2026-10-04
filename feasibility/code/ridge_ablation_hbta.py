"""Is the gain of the noise-aware CS + FIR (section 8) due to the CS error model or simply to stronger regularisation?

The noise-aware FIR adds (1-q)*eps_a to the diagonal of the regressor covariance; eps_a ~ 2-25 % of the node variance,
i.e. a ridge 10-100x larger than the default LAM = 1e-3 (relative).  On damaged records (distribution shift) stronger
ridge may help by itself.  This script, FIR L = 8 only (cheap):
  A. healthy group CV of the FIR ridge (same folds as cv_nugget.py group: leave-one-excitation-group-out on UDS),
     full-data inputs; relative ridge grid RIDGES (added as rho * mean prior variance on the diagonal, per node and lag)
  B. on the 8 energetic test segments x q (0.25, 0.5), same masks as hbta_joint_test.py:
       full_fir(rho)     : FIR on the FULL surviving data (no sub-sampling) with ridge rho      -> regularisation alone
       cs_fill_fir(rho)  : FIR on the CS-filled surviving data with ridge rho
       cs_fill_fir_nz    : the noise-aware design of section 8 (input noise (1-q)*eps_a, eps_a from self-validation)
     rho in RIDGES and rho_cv (from A).
Usage: python ridge_ablation_hbta.py cv | test <q> <segment> | combine
"""
from __future__ import annotations

import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
from scipy.fft import dct

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import lagged  # noqa: E402
from hybrid_hbta import ENERGETIC, KMAX, WCS, fir_design, omp, seed  # noqa: E402

LF = 8
RIDGES = np.array([0.0, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1])   # extra ridge relative to the mean prior variance;
                                                                # 0 = the default design (only LAM = 1e-3 of fir_index)
EDGE = 32


def lagged_sums_L8(Y):
    Y = np.asarray(Y, float); n, T = Y.shape
    S = np.zeros((4 * LF + 1, n, n))
    for tau in range(0, 2 * LF + 1):
        M = Y[:, : T - tau] @ Y[:, tau:].T
        S[tau + 2 * LF] = M
        if tau:
            S[2 * LF - tau] = M.T
    return S, T - 2 * LF


def design(C, A, O, rho):
    """FIR with ridge rho * mean prior variance added per node and lag (same form as the input-noise term)."""
    s = float(np.mean(np.diag(C[2 * LF])))
    return fir_design(C, 2 * LF, LF, A, O, np.full(len(A), rho * s))


def predict(Y, A, W, T):
    out = np.zeros((W.shape[1], T)); out[:, LF:T - LF] = (lagged(Y[A], LF) @ W).T
    return out


def nmse(t, p):
    return float(np.sum((t - p) ** 2) / np.sum(t ** 2))


def cv() -> None:
    z = np.load(RES / "cv_cache_hbta.npz", allow_pickle=True)
    recs, names, pats = list(z["recs"]), [str(x) for x in z["names"]], z["pats"].item()
    sums = [lagged_sums_L8(Y) for Y in recs]
    groups = {}
    for i, nm in enumerate(names):
        t = nm.split("_"); groups.setdefault(f"{t[1]}_{t[3]}_{t[4]}", []).append(i)
    rows = []
    for g, idx in groups.items():
        tr = [i for i in range(len(recs)) if i not in idx]
        C = sum(sums[i][0] for i in tr) / sum(sums[i][1] for i in tr)
        n = recs[0].shape[0]
        for pname, lost in pats.items():
            O = np.array(lost); A = np.array([i for i in range(n) if i not in lost])
            err = np.zeros(len(RIDGES)); en = 0.0
            Wall = np.concatenate([design(C, A, O, r) for r in RIDGES], axis=1)       # (features, |O| * n_ridges)
            for i in idx:
                Y = recs[i]; T = Y.shape[1]; tru = Y[O][:, EDGE:T - EDGE]; en += float(np.sum(tru ** 2))
                P = lagged(Y[A], LF) @ Wall                                            # rows = times LF .. T-LF-1
                for k in range(len(RIDGES)):
                    p = P[EDGE - LF:T - LF - EDGE, k * len(O):(k + 1) * len(O)].T
                    err[k] += float(np.sum((tru - p) ** 2))
            rows.append(dict(fold=g, pattern=pname, nmse=(err / en).tolist()))
            print(f"[cv] {g} {pname}: best rho {RIDGES[int(np.argmin(err))]:g}", flush=True)
    M = np.log(np.array([r["nmse"] for r in rows])); score = M.mean(axis=0)
    best = float(RIDGES[int(np.argmin(score))])
    out = dict(ridges=RIDGES.tolist(), chosen=best, geo_mean_rel=np.exp(score - score.min()).tolist(), rows=rows,
               per_pattern={p: float(RIDGES[int(np.argmin(np.mean([np.log(r["nmse"]) for r in rows if r["pattern"] == p], axis=0)))]) for p in pats})
    json.dump(out, open(RES / "ridge_cv_hbta.json", "w"), indent=1)
    print(f"== chosen FIR ridge (healthy group CV) = {best:g}; per pattern {out['per_pattern']}; rel: "
          + " ".join(f"{r:g}:{v:.3f}" for r, v in zip(RIDGES, out["geo_mean_rel"])), flush=True)


def test(q: float, si: int) -> None:
    t0 = time.time()
    rho_cv = json.load(open(RES / "ridge_cv_hbta.json"))["chosen"]
    z = np.load(RES / "hbta_test_segments.npz", allow_pickle=True)
    Yt = z["segs"][si].astype(float); pats = z["pats"][0]; n, T = Yt.shape
    rng = np.random.default_rng(int(q * 1000))
    for _ in range(si + 1):
        keep = rng.random((n, T)) < q
    Cf = np.load(RES / "hbta_cov_cache.npz")["Cf"]
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    Ycs = Yt.copy(); eps = np.zeros(n)                         # identical to hybrid_hbta.job (same seeds)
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
    Yfill = np.where(keep, Yt, Ycs)
    s = float(np.mean(np.diag(Cf[2 * LF])))
    out = dict(q=q, segment=si, rho_cv=rho_cv, ridges=RIDGES.tolist(), patterns={})
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); tru = Yt[O][:, EDGE:T - EDGE]
        r = {"full_fir": [], "cs_fill_fir": []}
        for rho in list(RIDGES) + [rho_cv]:
            W = design(Cf, A, O, rho)
            r["full_fir"].append(nmse(tru, predict(Yt, A, W, T)[:, EDGE:T - EDGE]))
            r["cs_fill_fir"].append(nmse(tru, predict(Yfill, A, W, T)[:, EDGE:T - EDGE]))
        in_nz = (1 - q) * eps[A]
        r["cs_fill_fir_nz"] = nmse(tru, predict(Yfill, A, fir_design(Cf, 2 * LF, LF, A, O, in_nz), T)[:, EDGE:T - EDGE])
        r["nz_equiv_rho"] = float(np.mean(in_nz) / s)
        out["patterns"][pname] = r
        print(f"[q={q} seg {si} {time.time() - t0:4.0f}s] {pname}: nz={r['cs_fill_fir_nz']:.4f} (equiv rho {r['nz_equiv_rho']:.3f}); "
              f"full_fir(rho) " + " ".join(f"{x:.3f}" for x in r["full_fir"]) + "; cs_fill(rho) " + " ".join(f"{x:.3f}" for x in r["cs_fill_fir"]), flush=True)
    (RES / "ridge_parts").mkdir(exist_ok=True)
    json.dump(out, open(RES / "ridge_parts" / f"q{q}_s{si}.json", "w"), indent=1)


def combine() -> None:
    cvj = json.load(open(RES / "ridge_cv_hbta.json")); rho_cv = cvj["chosen"]
    labels = [f"{r:g}" for r in RIDGES] + [f"cv={rho_cv:g}"]
    lines = [f"Healthy group-CV FIR ridge: {rho_cv:g} (geometric-mean NMSE rel. to best: "
             + ", ".join(f"{r:g}:{v:.3f}" for r, v in zip(RIDGES, cvj["geo_mean_rel"])) + ")"]
    for q in (0.25, 0.5):
        parts = [json.load(open(f)) for f in sorted((RES / "ridge_parts").glob(f"q{q}_s*.json"))]
        hyb = {p["segment"]: p for p in (json.load(open(f)) for f in sorted((RES / "hybrid_parts").glob(f"q{q}_s*.json")))}
        if not parts:
            continue
        lines.append(f"\n**q = {q}** ({len(parts)} energetic segments), median NMSE on the lost nodes\n")
        lines.append("| Pattern | inputs | " + " | ".join(f"ρ={l}" for l in labels) + " | noise-aware (equiv ρ) | GJ 3e-4 | hybrid |")
        lines.append("|---|---|" + "---|" * (len(labels) + 3))
        for pn in parts[0]["patterns"]:
            fu = np.median([p["patterns"][pn]["full_fir"] for p in parts], axis=0)
            cs = np.median([p["patterns"][pn]["cs_fill_fir"] for p in parts], axis=0)
            nz = np.median([p["patterns"][pn]["cs_fill_fir_nz"] for p in parts]); eq = np.median([p["patterns"][pn]["nz_equiv_rho"] for p in parts])
            gj = np.median([hyb[p["segment"]]["patterns"][pn]["gj"] for p in parts if p["segment"] in hyb]) if hyb else float("nan")
            hy = np.median([hyb[p["segment"]]["patterns"][pn]["hybrid"] for p in parts if p["segment"] in hyb]) if hyb else float("nan")
            lines.append(f"| {pn} | full data | " + " | ".join(f"{v:.3f}" for v in fu) + " | | | |")
            lines.append(f"| {pn} | CS-filled | " + " | ".join(f"{v:.3f}" for v in cs) + f" | {nz:.3f} ({eq:.3f}) | {gj:.3f} | {hy:.3f} |")
    txt = "\n".join(lines); print(txt)
    (RES / "ridge_ablation_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "cv":
        cv()
    elif sys.argv[1] == "test":
        test(float(sys.argv[2]), int(sys.argv[3]))
    else:
        combine()
