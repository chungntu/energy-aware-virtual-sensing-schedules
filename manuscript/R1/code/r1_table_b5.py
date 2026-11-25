"""R1: values of Table B5 (busiest node and time sharing), from results/r1/step2_load.json and step2b_*.json.

Per data set (Hardanger; HBTA under broadband noise and under the sine sweep) and c in (2, 8):
  busiest node / share : energy of the busiest survivor divided by that of a staggered node (m + c), median (range)
  fixed                : NMSE staggered / NMSE design (one fixed schedule, no shifting pass), median (range)
  time sharing         : NMSE staggered / time-averaged NMSE of the time-shared schedules (alpha = 1), median (range),
                         and number of cases in which time sharing is more accurate than the staggered schedule
"""
import glob
import json

import numpy as np

from r1_paths import RES

R = RES / "r1"
load = json.load(open(R / "step2_load.json"))
rows = []
for f in sorted(glob.glob(str(R / "step2b_*.json"))):
    d = json.load(open(f)); ds = "hardanger" if "hardanger" in f.replace("\\", "/").split("/")[-1] else "hbta"
    for key, v in d.items():
        if v["alpha"] != 1.0:
            continue
        for lab in v["stag_nmse"]:
            rows.append(dict(ds=ds, lab=lab, c=v["c"], fixed=v["stag_nmse"][lab] / v["design_alone_nmse"][lab],
                             ts=v["stag_nmse"][lab] / v["timeshare_nmse"][lab], drain=v["max_avg_drain_over_share"]))
fmt = lambda x: f"{np.median(x):.2f} ({min(x):.2f}--{max(x):.2f})"  # noqa: E731
out = []
for ds, lab, name in (("hardanger", "storm", "Hardanger"), ("hbta", "NM", "HBTA, broadband noise"), ("hbta", "SM", "HBTA, sine sweep")):
    for c in (2, 8):
        L = [r["max_over_share"] for r in load if r["data"] == ds and r["c"] == c]
        T = [r for r in rows if r["ds"] == ds and r["lab"] == lab and r["c"] == c]
        line = dict(data=name, c=c, cases=len(T), busiest=fmt(L), fixed=fmt([r["fixed"] for r in T]),
                    timeshare=fmt([r["ts"] for r in T]), wins=f"{sum(r['ts'] > 1 for r in T)}/{len(T)}",
                    max_drain=max(r["drain"] for r in T))
        out.append(line); print(line)
json.dump(out, open(R / "table_b5.json", "w"), indent=1)
