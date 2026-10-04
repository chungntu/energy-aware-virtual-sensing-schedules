"""Summarise hbta_joint_q{q}_nug{nug}.json: medians over all segments and over energetic segments only."""
import json
import sys
from pathlib import Path

import numpy as np

D = Path(sys.argv[1]); files = sys.argv[2:]
E_MIN = 0.05                                   # segment energy / healthy prior energy; below = near-silent sweep ends
for f in files:
    r = json.load(open(D / f)); e = np.array(r["energy_ratio"]); ok = e >= E_MIN
    print(f"\n**{f}**: q = {r['q']}, nugget = {r['nugget']}, {len(e)} segments, {ok.sum()} energetic (E/E0 >= {E_MIN})\n")
    print("| Pattern | segments | full FIR | CS-DCT + FIR | joint Gaussian | r_cs | GJ better than CS in | median CS/GJ |")
    print("|---|---|---|---|---|---|---|---|")
    for p, d in r["raw"].items():
        for lab, m in (("all", np.ones_like(ok)), ("energetic", ok)):
            full, cs, gj, rc = (np.array(d[k])[m[:len(d[k])]] for k in ("full_fir", "cs_dct_fir", "gauss_joint", "r_cs"))
            print(f"| {p} | {lab} ({len(cs)}) | {np.median(full):.3f} | {np.median(cs):.3f} | **{np.median(gj):.3f}** | {np.median(rc):.3f} | {np.sum(gj < cs)}/{len(cs)} | {np.median(cs / gj):.2f}× |")
    s = r["surv"]
    print("\nMissing samples of the surviving nodes (NMSE, median, all segments): " + "; ".join(
        f"{p}: CS-DCT {np.median(v['cs_dct']):.3f}, GJ {np.median(v['gauss_joint']):.3f}" for p, v in s.items()))
