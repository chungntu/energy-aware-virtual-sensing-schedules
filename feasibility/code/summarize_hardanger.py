"""Summarise feasibility_{axis}.json (Hardanger test 1) into Markdown tables."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out"
FAIR = ("seq_gauss_fir", "interp_fir_rt", "somp_fir", "cs_dct_fir", "interp_fir", "gauss_spatial")
SCH = ("random", "burst_stag", "burst_sync")
QS = ("0.5", "0.25", "0.1")
lines = []
allr, allg, wins, ratios = [], [], 0, []
for ax in ("y_lateral", "z_vertical"):
    r = json.load(open(D / f"feasibility_{ax}.json"))
    pats = list(r)
    lines.append(f"\n**{ax}** (median over {len(pats)} outage patterns: {', '.join(pats)})\n")
    lines.append("| Sampling | q | r_cs | gauss_joint | interp_fir_rt | seq_gauss_fir | somp_fir | cs_dct_fir (original) | gauss_spatial | ratio best fair / gauss_joint (min–max over patterns) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for s in SCH:
        for q in QS:
            k = f"{s}_q{q}"
            rows = [r[p][k] for p in pats]
            med = {m: np.median([x[m] for x in rows]) for m in ("r_cs", "gauss_joint") + FAIR}
            rr = [min(x[m] for m in FAIR) / x["gauss_joint"] for x in rows]
            wins += sum(v > 1 for v in rr); ratios += rr
            allr += [x["r_cs"] for x in rows]; allg += [x["gauss_joint"] for x in rows]
            lines.append(f"| {s} | {q} | {med['r_cs']:.3f} | **{med['gauss_joint']:.3f}** | {med['interp_fir_rt']:.3f} | {med['seq_gauss_fir']:.3f} | {med['somp_fir']:.3f} | {med['cs_dct_fir']:.2f} | {med['gauss_spatial']:.2f} | {np.median(rr):.1f}× ({min(rr):.1f}–{max(rr):.1f}) |")
    # schedule effect per pattern
    lines.append("\nSchedule effect (gauss_joint NMSE ratio vs random; r_cs ratio in brackets), median over patterns:\n")
    lines.append("| q | burst_stag / random | burst_sync / random |")
    lines.append("|---|---|---|")
    for q in QS:
        st = [r[p][f"burst_stag_q{q}"]["gauss_joint"] / r[p][f"random_q{q}"]["gauss_joint"] for p in pats]
        sy = [r[p][f"burst_sync_q{q}"]["gauss_joint"] / r[p][f"random_q{q}"]["gauss_joint"] for p in pats]
        rst = [r[p][f"burst_stag_q{q}"]["r_cs"] / r[p][f"random_q{q}"]["r_cs"] for p in pats]
        rsy = [r[p][f"burst_sync_q{q}"]["r_cs"] / r[p][f"random_q{q}"]["r_cs"] for p in pats]
        lines.append(f"| {q} | {np.median(st):.2f} [{np.median(rst):.2f}] | {np.median(sy):.2f} [{np.median(rsy):.2f}] |")
    order_ok = sum((r[p][f"burst_sync_q{q}"]["r_cs"] > r[p][f"burst_stag_q{q}"]["r_cs"]) == (r[p][f"burst_sync_q{q}"]["gauss_joint"] > r[p][f"burst_stag_q{q}"]["gauss_joint"]) for p in pats for q in QS)
    lines.append(f"\nr_cs orders sync vs stag correctly in {order_ok}/{len(pats) * len(QS)} (pattern, q) cells.")
rho = spearmanr(allr, allg).statistic
lines.append(f"\n**Overall:** gauss_joint beats every other method in {wins}/{len(ratios)} cells; ratio to best other method median {np.median(ratios):.1f}× (range {min(ratios):.1f}–{max(ratios):.1f}×). Spearman(r_cs, gauss_joint NMSE) over all {len(allr)} cells = {rho:.3f}; median NMSE / r_cs = {np.median(np.array(allg) / np.array(allr)):.2f}.")
print("\n".join(lines))
