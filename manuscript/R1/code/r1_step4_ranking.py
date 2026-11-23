"""R1 step 4 (R2.5): does the predicted error pick the better schedule on each damaged HBTA record?

For each failure pattern, q in (0.25, 0.1) and c in (0, 2, 8, 32), a pool of schedules with the same energy E_ref:
  synchronised; 5 staggered draws; equal bursts with optimised phases; the c = 0 design; the c-aware design;
  the random concentration rule (k in |A|/4, |A|/3, |A|/2; 3 draws each); the correlation rule (k grid).
(No final phase pass for the designs, to keep the run short.)  Each schedule's NMSE is computed on every damaged
P2 record separately (DS1-DS8 x {NM, SM}).  Per damage state and excitation, over all pairs of schedules in the same
cell (same pattern, q, c): share of pairs that r_cs orders as the realised NMSE does, and share of cells in which
the schedule with the lowest r_cs also has the lowest NMSE (or within 5 % of it).
Usage: python r1_step4_ranking.py <pattern> <q>   (one HBTA pattern and q per process) | combine
Output: R1/results/r1/step4_<pattern>_<q>.json, step4_summary.json
"""
from __future__ import annotations

import itertools
import json
import sys
import time

import numpy as np

from burst_design import WIN, burst_mask, opt_phases, realised
from period_design import greedy_period
from r1_common import load_hbta, make_model
from r1_paths import RES
from r1_step3_corr_baseline import k_grid, scores

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
C_VALUES = (0, 2, 8, 32)


def pool_for(model, n, A, q, c, sl, rng):
    m = int(round(q * WIN)); E = len(A) * (m + c); P = {}
    P["sync"] = burst_mask(n, {a: (0, m) for a in A})
    for i in range(5):
        P[f"stag{i}"] = burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A})
    ph, _ = opt_phases(model, n, A, {a: m for a in A}, rng, sweeps=1, step=4)
    P["opt_phase"] = burst_mask(n, {a: (ph[a], m) for a in A})
    P["design_c0"] = greedy_period(model, n, A, 0, len(A) * m, WIN)
    P["design_c"] = greedy_period(model, n, A, c, E, WIN)
    for frac in (4, 3, 2):
        k = max(1, int(round(len(A) / frac))); L = WIN if E / k >= WIN else int(E // k) - c
        if L < 1:
            continue
        for d in range(3):
            nodes = rng.choice(A, size=k, replace=False)
            P[f"conc_k{k}_{d}"] = burst_mask(n, {int(a): (int(rng.integers(WIN)), L) for a in nodes})
    order = sorted(A, key=lambda a: -sl[int(a)])
    for k in k_grid(len(A)):
        L = WIN if E / k >= WIN else int(E // k) - c
        if L >= 1:
            P[f"corr_k{k}"] = burst_mask(n, {int(a): (int(round(i * WIN / k)) % WIN, L) for i, a in enumerate(order[:k])})
    return P


def run(pname, q):
    t0 = time.time(); D = load_hbta(); n = D["n"]; lost = D["pats"][pname]
    segs = D["test"]["NM"] + D["test"]["SM"]
    info = [s for s in D["info"] if "_NM_" in s] + [s for s in D["info"] if "_SM_" in s]
    model, A = make_model(D, lost); sl, _ = scores(D["J"], n, A, lost); res = {}
    for c in C_VALUES:
        P = pool_for(model, n, A, q, c, sl, np.random.default_rng(7))
        cell = {}
        for name, M in P.items():
            r, obs, K = model.gain(M)
            cell[name] = dict(rcs=float(r), nmse=dict(zip(info, map(float, realised(segs, obs, K, model.O)))))
        res[f"c{c}"] = cell
        print(f"[{pname} q={q} c={c} {time.time() - t0:5.0f}s] {len(P)} schedules", flush=True)
    json.dump(res, open(OUT / f"step4_{pname}_{q}.json", "w"), indent=1)


def combine():
    import glob
    per = {}                                                    # (state, exc) -> lists
    for f in sorted(glob.glob(str(OUT / "step4_*_0.*.json"))):
        d = json.load(open(f))
        for cname, cell in d.items():
            names = list(cell); recs = list(cell[names[0]]["nmse"])
            for rec in recs:
                ds = rec.split("_")[2]; exc = rec.split("_")[3]; key = f"{ds}|{exc}"
                r = np.array([cell[s]["rcs"] for s in names]); e = np.array([cell[s]["nmse"][rec] for s in names])
                conc = [np.sign(r[i] - r[j]) == np.sign(e[i] - e[j]) for i, j in itertools.combinations(range(len(names)), 2) if r[i] != r[j]]
                ib = int(np.argmin(r))
                st = per.setdefault(key, dict(pairs_ok=0, pairs=0, top1=0, top1_5pct=0, cells=0, design_vs_stag=0))
                st["pairs_ok"] += int(np.sum(conc)); st["pairs"] += len(conc); st["cells"] += 1
                st["top1"] += int(e[ib] <= e.min() + 1e-15); st["top1_5pct"] += int(e[ib] <= 1.05 * e.min())
                st["design_vs_stag"] += int(cell["design_c"]["nmse"][rec] < np.median([cell[f"stag{i}"]["nmse"][rec] for i in range(5)]))
    out = {k: dict(**v, pair_agreement=v["pairs_ok"] / v["pairs"]) for k, v in sorted(per.items())}
    json.dump(out, open(OUT / "step4_summary.json", "w"), indent=1)
    print("| State | Excitation | Cells | Pairs ordered as NMSE | Lowest r_cs is best | ... within 5 % | Design beats staggered |")
    for k, v in out.items():
        s, e = k.split("|")
        print(f"| {s} | {e} | {v['cells']} | {v['pair_agreement']:.3f} ({v['pairs_ok']}/{v['pairs']}) | {v['top1']}/{v['cells']} | {v['top1_5pct']}/{v['cells']} | {v['design_vs_stag']}/{v['cells']} |")


if __name__ == "__main__":
    if sys.argv[1] == "combine":
        combine()
    else:
        run(sys.argv[1], float(sys.argv[2]))
