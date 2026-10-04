"""Section 9: broadband vs narrow-band excitation on the SAME structure and damage state (HBTA, damaged records).

Pairs P2_DS{k}_NM_Z (shaker noise, broadband) and P2_DS{k}_SM_Z (sine sweep, narrow-band at any instant), k = 1..8:
same damage state, shaker position P2 and direction Z; only the excitation type differs.  Middle 8192-sample chunk of each
record; random masks q in (0.25, 0.5) (zlib.crc32 seeds); the 4 outage patterns of section 3; healthy covariance from all
10 UDS records (hbta_cov_cache.npz, as in sections 3, 7, 8).
Methods on the lost nodes, all scored on [32, T-32):
  full_fir8    : FIR L=8 on the FULL surviving data (no sub-sampling)            -> reference / floor of the spatial step
  cs_fir8      : CS-DCT (OMP) output everywhere + FIR L=8                        -> the original CS-DCT + FIR
  cs_fir8_fill : CS only at missing samples + FIR L=8
  cs_fir32_nz  : CS fill + FIR L=32 designed with input noise (1-q)*eps_a        -> best variant of section 8
  gj_3e-4      : joint Gaussian on the observed samples, nugget 3e-4 (group-CV value, section 7)
  gj_1e-2      : same with nugget 1e-2 (sensitivity)
Usage: python nmsm_hbta.py prep | job <q> <index 0..15> | combine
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
from hybrid_hbta import KMAX, WCS, WIN, fir_design, fir_predict, joint_cov, nmse, omp, seed, sliding  # noqa: E402

CHUNK, EDGE = 8192, 32
KEYS = ("full_fir8", "cs_fir8", "cs_fir8_fill", "cs_fir32_nz", "gj_3e-4", "gj_1e-2")


def prep() -> None:
    import run_hbta
    from cv_nugget import hbta_patterns
    xyz, names, recs = run_hbta.load("z")
    by = {r["name"]: r for r in recs}
    segs, info = [], []
    for k in range(1, 9):
        for exc in ("NM", "SM"):
            nm = f"MVS_P2_DS{k}_{exc}_Z_01"
            Y = by[nm]["Y"]; s0 = (Y.shape[1] - CHUNK) // 2
            segs.append(Y[:, s0:s0 + CHUNK]); info.append(nm)
    pats = np.empty(1, dtype=object); pats[0] = hbta_patterns(xyz, names)
    np.savez(RES / "hbta_nmsm_segments.npz", segs=np.array(segs), info=np.array(info), pats=pats)
    print("cached", info)


def job(q: float, si: int) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    Yt = z["segs"][si].astype(float); name = str(z["info"][si]); pats = z["pats"][0]; n, T = Yt.shape
    cov = np.load(RES / "hbta_cov_cache.npz"); Cj, Cf = cov["Cj"], cov["Cf"]
    J = joint_cov(Cj, n); s = np.trace(J) / J.shape[0]
    energy = float(np.mean(Yt ** 2) / np.mean(np.diag(Cj[64])))
    keep = np.random.default_rng(seed("nmsm", q, name)).random((n, T)) < q
    D = dct(np.eye(4 * WCS), axis=0, norm="ortho")[:WCS]
    Ycs = Yt.copy(); eps = np.zeros(n)
    for a in range(n):
        se, cnt = 0.0, 0
        hv = np.random.default_rng(seed("selfval_nmsm", q, name, a))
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
    cs_err = float(np.median([np.mean((Ycs[a] - Yt[a])[~keep[a]] ** 2) / Yt[a].var() for a in range(n)]))
    print(f"[q={q} {name} E/E0={energy:.2f}] CS done ({time.time() - t0:.0f}s); surviving-node CS error/var = {cs_err:.3f}", flush=True)
    out = dict(q=q, record=name, excitation=name.split("_")[3], damage=name.split("_")[2], energy_ratio=energy,
               cs_missing_err_rel=cs_err, patterns={})
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); tru = Yt[O][:, EDGE:T - EDGE]
        lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
        W8 = fir_from_cov(Cf, 8, A, O)[0]
        r = dict(full_fir8=nmse(tru, fir_predict(Yt, A, W8, 8, T)[:, EDGE:T - EDGE]),
                 cs_fir8=nmse(tru, fir_predict(Ycs, A, W8, 8, T)[:, EDGE:T - EDGE]),
                 cs_fir8_fill=nmse(tru, fir_predict(Yfill, A, W8, 8, T)[:, EDGE:T - EDGE]),
                 cs_fir32_nz=nmse(tru, fir_predict(Yfill, A, fir_design(Cj, 64, 32, A, O, (1 - q) * eps[A]), 32, T)[:, EDGE:T - EDGE]))
        for lab, nu in (("gj_3e-4", 3e-4), ("gj_1e-2", 1e-2)):
            def fn(w, nu=nu):
                m = np.zeros((n, WIN), bool); m[A] = keep[A, w:w + WIN]
                idx = np.flatnonzero(m.reshape(-1))
                return idx, Yt[:, w:w + WIN].reshape(-1)[idx], np.full(len(idx), nu * s)
            r[lab] = nmse(tru, sliding(J, None, None, lost_idx, fn, T, len(O))[:, EDGE:T - EDGE])
        out["patterns"][pname] = r
        print(f"[q={q} {name} {time.time() - t0:5.0f}s] {pname}: " + " ".join(f"{k}={v:.4f}" for k, v in r.items()), flush=True)
    (RES / "nmsm_parts").mkdir(exist_ok=True)
    json.dump(out, open(RES / "nmsm_parts" / f"q{q}_i{si}.json", "w"), indent=1)


def combine() -> None:
    lines, summary = [], {}
    for q in (0.25, 0.5):
        P = [json.load(open(f)) for f in sorted((RES / "nmsm_parts").glob(f"q{q}_i*.json"))]
        if not P:
            continue
        summary[str(q)] = {}
        for exc in ("NM", "SM"):
            S = [p for p in P if p["excitation"] == exc]
            lines.append(f"\n**q = {q}, {exc}** ({len(S)} damaged records; E/E0 median {np.median([p['energy_ratio'] for p in S]):.2f}; "
                         f"surviving-node CS error/var median {np.median([p['cs_missing_err_rel'] for p in S]):.3f})\n")
            lines.append("| Pattern | " + " | ".join(KEYS) + " | GJ(3e-4) < CS-DCT+FIR8 | GJ(3e-4) < CS+FIR32nz | CS8/GJ | CS32nz/GJ |")
            lines.append("|---|" + "---|" * (len(KEYS) + 4))
            summary[str(q)][exc] = {}
            for pn in S[0]["patterns"]:
                v = {k: np.array([p["patterns"][pn][k] for p in S]) for k in KEYS}
                g = v["gj_3e-4"]
                row = dict(median={k: float(np.median(v[k])) for k in KEYS}, gj_beats_cs8=int(np.sum(g < v["cs_fir8"])),
                           gj_beats_cs32nz=int(np.sum(g < v["cs_fir32_nz"])), cs8_over_gj=float(np.median(v["cs_fir8"] / g)),
                           cs32nz_over_gj=float(np.median(v["cs_fir32_nz"] / g)))
                summary[str(q)][exc][pn] = row
                lines.append(f"| {pn} | " + " | ".join(f"{np.median(v[k]):.4f}" for k in KEYS)
                             + f" | {row['gj_beats_cs8']}/{len(S)} | {row['gj_beats_cs32nz']}/{len(S)} | {row['cs8_over_gj']:.2f}× | {row['cs32nz_over_gj']:.2f}× |")
    txt = "\n".join(lines); print(txt)
    (RES / "nmsm_summary.md").write_text(txt, encoding="utf-8")
    json.dump(summary, open(RES / "nmsm_summary.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        prep()
    elif sys.argv[1] == "job":
        job(float(sys.argv[2]), int(sys.argv[3]))
    else:
        combine()
