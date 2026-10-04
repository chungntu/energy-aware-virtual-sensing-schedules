"""Computed parts of Tables 1, 3 and 4 of VS4 (PAPER_TOC.md), printed as Markdown; manuscript/tables/*.md quote this output.
Table 3 rows with c >= 8 and the period columns are PROVISIONAL until the energy-accounting fix (FEASIBILITY_TEST.md section 17)."""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")


def rng_str(v):
    v = np.asarray(v, float)
    return f"{np.median(v):.2f}× ({v.min():.2f}–{v.max():.2f})"


def table1_counts():
    c = np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True)
    src, full = c["source"], c["present"].all(axis=1)
    tr = ~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full
    te = np.isin(src, ["StormOle", "StormUrd"]) & full
    print(f"Hardanger: n_nodes={c['present'].shape[1]}, fs={float(c['fs'])}, record shape={c['Y'].shape}, "
          f"train={int(tr.sum())} ({sorted(set(src[tr]))}), test={int(te.sum())} ({sorted(set(src[te]))})")
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    info = [str(x) for x in z["info"]]
    print(f"HBTA NM/SM: segments={z['segs'].shape}, NM={sum('_NM_' in i for i in info)}, SM={sum('_SM_' in i for i in info)}, "
          f"patterns={ {k: len(v) for k, v in z['pats'][0].items()} }")


def table3():
    rows = json.load(open(RES / "wake_cost_rows.json"))
    print("\n| Data | c | cells | staggered / designed | wins vs staggered | synchronised / designed | wake-ups designed / staggered |")
    print("|---|---|---|---|---|---|---|")
    for ds, lab, name in (("hardanger", "storm", "Hardanger"), ("hbta", "NM", "HBTA NM"), ("hbta", "SM", "HBTA SM")):
        for c in (0, 2, 8, 32):
            R = [r for r in rows if r["dataset"] == ds and r["test"] == lab and r["c"] == c]
            st = [r["burst_stag"] / r["burst_greedy_c"] for r in R]
            sy = [r["burst_sync"] / r["burst_greedy_c"] for r in R]
            wk = [r["wk_burst_greedy_c"] / r["wk_burst_stag"] for r in R]
            print(f"| {name} | {c} | {len(R)} | {rng_str(st)} | {sum(x > 1 for x in st)}/{len(R)} | {rng_str(sy)} | {np.median(wk):.2f} |")
    pr = json.load(open(RES / "period_rows.json"))
    print("\n| Data | c | ratio staggered(P=64)/designed at P = 64 | 128 | 256 | 512 | best P |")
    print("|---|---|---|---|---|---|---|")
    for ds, lab, name in (("hardanger", "storm", "Hardanger"), ("hbta", "NM", "HBTA NM"), ("hbta", "SM", "HBTA SM")):
        for c in (0, 8, 32):
            vals = {}
            for P in (64, 128, 256, 512):
                R = [r for r in pr if r["ds"] == ds and r["test"] == lab and r["c"] == c and r["P"] == P]
                if R:
                    vals[P] = np.median([r["cell"]["stag64"][f"nmse_{lab}"] / r["cell"]["greedyP_c"][f"nmse_{lab}"] for r in R])
            cells = " | ".join(f"{vals[P]:.2f}×" if P in vals else "–" for P in (64, 128, 256, 512))
            print(f"| {name} | {c} | {cells} | {max(vals, key=vals.get)} |")


def table4():
    print("\n| Data | c | extra failed node | cells | staggered / old | old beats staggered | old / redesigned | staggered / redesigned |")
    print("|---|---|---|---|---|---|---|---|")
    total = wins = 0
    for ds, labs in (("hardanger", ("storm",)), ("hbta", ("NM", "SM"))):
        parts = [json.load(open(f)) for f in glob.glob(str(RES / "robust_parts" / f"{ds}_*.json"))]
        for lab in labs:
            for c in ("c0", "c8"):
                for kind in ("heaviest", "random"):
                    so, on, sn = [], [], []
                    for d in parts:
                        for p in d.values():
                            for k, v in p[c].items():
                                if k.startswith(kind):
                                    key = f"nmse_{lab}"
                                    so.append(v["stag"][key] / v["design_old"][key])
                                    on.append(v["design_old"][key] / v["design_new"][key])
                                    sn.append(v["stag"][key] / v["design_new"][key])
                    w = sum(x > 1 for x in so); total += len(so); wins += w
                    name = "Hardanger" if ds == "hardanger" else f"HBTA {lab}"
                    print(f"| {name} | {c[1:]} | {kind} | {len(so)} | {rng_str(so)} | {w}/{len(so)} | {rng_str(on)} | {np.median(sn):.2f}× |")
    print(f"\nold design beats staggered in {wins}/{total} cells")


if __name__ == "__main__":
    table1_counts()
    table3()
    table4()
