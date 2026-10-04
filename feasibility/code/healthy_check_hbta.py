"""Section 8.3: does the noise-aware CS + FIR design (section 8) help or hurt WITHOUT damage-induced shift?

Healthy HBTA records (10 UDS) with leave-one-excitation-group-out covariances (same groups as cv_nugget.py group);
the middle 8192-sample chunk of each held-out record; random masks q in (0.25, 0.5) (zlib.crc32 seeds); same 4 patterns.
CS fill + label-free self-validation exactly as hybrid_hbta.job.  FIR variants only (cheap):
  full_fir8 (rho 0, 100 % data), full_fir8_r03 (rho 0.03, 100 % data), cs_fir8, cs_fir8_fill, cs_fir8_nz, cs_fir32, cs_fir32_nz
Usage: python healthy_check_hbta.py job <q> <record index 0..9> | combine
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.fft import dct

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from fir_index import fir_from_cov  # noqa: E402
from hybrid_hbta import KMAX, WCS, fir_design, fir_predict, nmse, omp, seed  # noqa: E402

CHUNK, EDGE = 8192, 32
KEYS = ("full_fir8", "full_fir8_r03", "cs_fir8", "cs_fir8_fill", "cs_fir8_nz", "cs_fir32", "cs_fir32_nz")


def job(q: float, i: int) -> None:
    t0 = time.time()
    z = np.load(RES / "cv_cache_hbta.npz", allow_pickle=True)
    S_r, N_r, recs, names, pats = z["S"], z["N"], list(z["recs"]), [str(x) for x in z["names"]], z["pats"].item()
    grp = lambda nm: "_".join(nm.split("_")[k] for k in (1, 3, 4))      # noqa: E731
    tr = [j for j in range(len(recs)) if grp(names[j]) != grp(names[i])]
    Cj = S_r[tr].sum(axis=0) / N_r[tr].sum()                    # tau = -64..64, index tau + 64
    Cf = Cj[64 - 16:64 + 17]                                     # tau = -16..16, index tau + 16 (L = 8 convention)
    Y = recs[i]; T0 = Y.shape[1]; s0 = (T0 - CHUNK) // 2; Yt = np.asarray(Y[:, s0:s0 + CHUNK], float); n, T = Yt.shape
    energy = float(np.mean(Yt ** 2) / np.mean(np.diag(Cj[64])))
    keep = np.random.default_rng(seed("healthy", q, i)).random((n, T)) < q
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    Ycs = Yt.copy(); eps = np.zeros(n)
    for a in range(n):
        se, cnt = 0.0, 0
        hv = np.random.default_rng(seed("selfval_healthy", q, i, a))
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
    s8 = float(np.mean(np.diag(Cf[16])))
    out = dict(q=q, record=names[i], energy_ratio=energy, patterns={})
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([k for k in range(n) if k not in lost]); tru = Yt[O][:, EDGE:T - EDGE]
        W8 = fir_from_cov(Cf, 8, A, O)[0]; in_nz = (1 - q) * eps[A]
        r = dict(
            full_fir8=nmse(tru, fir_predict(Yt, A, W8, 8, T)[:, EDGE:T - EDGE]),
            full_fir8_r03=nmse(tru, fir_predict(Yt, A, fir_design(Cf, 16, 8, A, O, np.full(len(A), 0.03 * s8)), 8, T)[:, EDGE:T - EDGE]),
            cs_fir8=nmse(tru, fir_predict(Ycs, A, W8, 8, T)[:, EDGE:T - EDGE]),
            cs_fir8_fill=nmse(tru, fir_predict(Yfill, A, W8, 8, T)[:, EDGE:T - EDGE]),
            cs_fir8_nz=nmse(tru, fir_predict(Yfill, A, fir_design(Cf, 16, 8, A, O, in_nz), 8, T)[:, EDGE:T - EDGE]),
            cs_fir32=nmse(tru, fir_predict(Yfill, A, fir_design(Cj, 64, 32, A, O, np.zeros(len(A))), 32, T)[:, EDGE:T - EDGE]),
            cs_fir32_nz=nmse(tru, fir_predict(Yfill, A, fir_design(Cj, 64, 32, A, O, in_nz), 32, T)[:, EDGE:T - EDGE]))
        out["patterns"][pname] = r
        print(f"[q={q} {names[i]} E/E0={energy:.2f} {time.time() - t0:4.0f}s] {pname}: " + " ".join(f"{k}={v:.4f}" for k, v in r.items()), flush=True)
    (RES / "healthy_parts").mkdir(exist_ok=True)
    json.dump(out, open(RES / "healthy_parts" / f"q{q}_r{i}.json", "w"), indent=1)


def combine() -> None:
    lines = []
    for q in (0.25, 0.5):
        P = [json.load(open(f)) for f in sorted((RES / "healthy_parts").glob(f"q{q}_r*.json"))]
        if not P:
            continue
        lines.append(f"\n**q = {q}** ({len(P)} healthy records, middle chunk; E/E0 median {np.median([p['energy_ratio'] for p in P]):.2f})\n")
        lines.append("| Pattern | " + " | ".join(KEYS) + " | nz better than fill (L8) | nz better than fill (L32) |")
        lines.append("|---|" + "---|" * (len(KEYS) + 2))
        for pn in P[0]["patterns"]:
            v = {k: np.array([p["patterns"][pn][k] for p in P]) for k in KEYS}
            lines.append(f"| {pn} | " + " | ".join(f"{np.median(v[k]):.4f}" for k in KEYS)
                         + f" | {int(np.sum(v['cs_fir8_nz'] < v['cs_fir8_fill']))}/{len(P)} | {int(np.sum(v['cs_fir32_nz'] < v['cs_fir32']))}/{len(P)} |")
    txt = "\n".join(lines); print(txt)
    (RES / "healthy_check_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "job":
        job(float(sys.argv[2]), int(sys.argv[3]))
    else:
        combine()
