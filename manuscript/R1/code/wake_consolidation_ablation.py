"""Section 11.2: is the gain of the c-aware design just 'consolidate energy into fewer nodes', or does r_cs-based selection
of WHICH nodes / phases / lengths matter?

Naive consolidation at the same energy E_ref = |A| (m + c): k randomly chosen surviving nodes, equal burst length
L = floor(E_ref / k) - c (capped at 64), random phases; k in {|A|/4, |A|/3, |A|/2, |A|} (k = |A| is the plain staggered
schedule); median over 5 draws per k.  The best k is picked ON THE TEST DATA (oracle, favourable to the baseline).
Compared with burst_greedy_c from wake_cost_design.py (results/wake_parts).
Usage: python wake_consolidation_ablation.py hardanger <axis> | hbta <pattern> <q> | combine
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
from burst_design import MAIN, Model, WIN, burst_mask, joint_cov, realised  # noqa: E402

C_VALUES = (2, 8, 32)


def naive(model, n, A, q, c, test_sets, rng):
    m = max(1, int(round(q * WIN))); E = len(A) * (m + c); out = {}
    ks = sorted({max(1, int(round(len(A) / frac))) for frac in (4, 3, 2, 1)} | {min(len(A), E // WIN)})
    for k in ks:
        L = WIN if E // k >= WIN else E // k - c          # whole-period recording pays no wake-up (fixed 03/10)
        if L < 1:
            continue
        vals = []
        for _ in range(5):
            nodes = rng.choice(A, size=k, replace=False)
            msk = burst_mask(n, {int(a): (int(rng.integers(WIN)), int(L)) for a in nodes})
            r, obs, K = model.gain(msk)
            vals.append([r] + [float(np.median(realised(segs, obs, K, model.O))) for segs in test_sets.values()])
        v = np.median(np.array(vals), axis=0)
        out[f"k={k}"] = dict(k=k, L=int(L), r_cs=float(v[0]), **{f"nmse_{lab}": float(x) for lab, x in zip(test_sets, v[1:])})
    return out


def hardanger(axis: str) -> None:
    from fir_index import lagged_cov
    from recoverability_core import build_patterns_generic
    t0 = time.time(); ax = {"y_lateral": 0, "z_vertical": 1}[axis]
    c_ = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c_["Y"], c_["present"], c_["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c_["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, ax] for r in tr], WIN // 2), n)
    test = {"storm": [Y[r, :, ax][:, :3584].astype(float) for r in te]}
    pats = {"nina_real": [0, 1, 3, 4, 14, 15, 18, 19], "one_side_east": [0, 3, 5, 7, 9, 11, 13, 14]}
    pats["random_0"] = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"][0]["lost"]
    res = {}
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J, O, 1e-6); model.O = O
        for q in (0.25, 0.1):
            for c in C_VALUES:
                res[f"{pname}|{q}|c{c}"] = naive(model, n, A, q, c, test, np.random.default_rng(5))
        print(f"[hardanger {axis} {time.time() - t0:4.0f}s] {pname} done", flush=True)
    (RES / "consol_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "consol_parts" / f"hardanger_{axis}.json", "w"), indent=1)


def hbta(pname: str, q: float) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    O = np.array(pats[pname]); A = np.array([i for i in range(n) if i not in pats[pname]]); model = Model(J, O, 3e-4); model.O = O
    res = {f"c{c}": naive(model, n, A, q, c, test, np.random.default_rng(5)) for c in C_VALUES}
    print(f"[hbta {pname} q={q} {time.time() - t0:4.0f}s] done", flush=True)
    (RES / "consol_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "consol_parts" / f"hbta_{pname}_{q}.json", "w"), indent=1)


def combine() -> None:
    lines = ["| Dataset (test) | c | cells | stag / greedy_c | best naive (oracle k) / greedy_c | greedy_c better than best naive | median oracle k / |A| |",
             "|---|---|---|---|---|---|---|"]
    rows = []
    for f in sorted((RES / "consol_parts").glob("*.json")):
        nv = json.load(open(f)); wk = json.load(open(RES / "wake_parts" / f.name))
        if f.stem.startswith("hardanger"):
            for key, d in nv.items():
                pname, q, c = key.split("|"); g = wk[f"{pname}|{q}"][c]
                rows.append(("hardanger", "storm", int(c[1:]), d, g))
        else:
            for c, d in nv.items():
                for lab in ("NM", "SM"):
                    rows.append(("hbta", lab, int(c[1:]), d, wk[c]))
    for ds, lab in (("hardanger", "storm"), ("hbta", "NM"), ("hbta", "SM")):
        for c in C_VALUES:
            R = [(d, g) for (D, L_, C, d, g) in rows if D == ds and L_ == lab and C == c]
            if not R:
                continue
            ratio_stag = [g["burst_stag"][f"nmse_{lab}"] / g["burst_greedy_c"][f"nmse_{lab}"] for d, g in R]
            best = [min(v[f"nmse_{lab}"] for v in d.values()) for d, g in R]
            kbest = [min(d.values(), key=lambda v: v[f"nmse_{lab}"])["k"] / max(v["k"] for v in d.values()) for d, g in R]
            ratio_naive = [b / g["burst_greedy_c"][f"nmse_{lab}"] for b, (d, g) in zip(best, R)]
            wins = sum(r > 1 for r in ratio_naive)
            lines.append(f"| {ds} ({lab}) | {c} | {len(R)} | {np.median(ratio_stag):.2f}× | {np.median(ratio_naive):.2f}× ({min(ratio_naive):.2f}–{max(ratio_naive):.2f}) | {wins}/{len(R)} | {np.median(kbest):.2f} |")
    txt = "\n".join(lines); print(txt)
    (RES / "wake_consolidation_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2], float(sys.argv[3]))
    else:
        combine()
