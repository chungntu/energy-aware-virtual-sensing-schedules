"""R1 step 8 (R1.6): computational cost and scaling of the schedule design and of the reconstruction.

Wall-clock times on one desktop computer (single process, 4 BLAS threads):
  design   : c-aware greedy (period 64) and the final phase pass, Hardanger (12 survivors, 20 x 64 = 1280 unknowns)
             and HBTA (40-49 survivors, 58 x 64 = 3712 unknowns), c in (0, 2, 8, 32), q = 0.25
  weights  : one-off computation of the reconstruction weights (one linear solve) for a schedule
  apply    : reconstruction of one 64-sample window (one matrix-vector product)
  scaling  : design time against the number of channels, using subsets of the HBTA channels (n = 20, 30, 40, 58,
             30 % of them failed at random), c = 8, q = 0.25
Output: R1/results/r1/step8_runtime.json
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

from burst_design import WIN, Model, opt_phases, burst_mask
from period_design import greedy_period
from r1_common import load_hardanger, load_hbta, make_model
from r1_paths import RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)


def time_design(model, n, A, q, c):
    m = int(round(q * WIN)); t = time.perf_counter()
    M = greedy_period(model, n, A, c, len(A) * (m + c), WIN); t_g = time.perf_counter() - t
    lengths = {a: int(M[a].sum()) for a in A}
    starts = {a: (int(np.flatnonzero(M[a] & ~np.roll(M[a], 1))[0]) if 0 < lengths[a] < WIN else 0) for a in A}
    t = time.perf_counter(); opt_phases(model, n, A, lengths, np.random.default_rng(0), sweeps=1, phases=starts); t_p = time.perf_counter() - t
    t = time.perf_counter(); r, obs, K = model.gain(M); t_w = time.perf_counter() - t
    x = np.random.default_rng(0).standard_normal(len(obs))
    t = time.perf_counter()
    for _ in range(1000):
        x @ K
    t_a = (time.perf_counter() - t) / 1000
    return dict(greedy_s=t_g, phase_pass_s=t_p, weights_s=t_w, apply_window_ms=1e3 * t_a, samples=int(M[A].sum()))


def main():
    res = dict(threads=os.environ.get("OMP_NUM_THREADS"), design={}, scaling={})
    D = load_hardanger("z_vertical")
    for p, lost in D["pats"].items():
        model, A = make_model(D, lost)
        for c in (0, 2, 8, 32):
            res["design"][f"hardanger|{p}|c{c}"] = time_design(model, D["n"], A, 0.25, c)
    H = load_hbta()
    for p, lost in H["pats"].items():
        model, A = make_model(H, lost)
        for c in (0, 2, 8, 32):
            res["design"][f"hbta|{p}|c{c}"] = time_design(model, H["n"], A, 0.25, c)
            print(p, c, res["design"][f"hbta|{p}|c{c}"], flush=True)
    rng = np.random.default_rng(3)
    for nsub in (20, 30, 40, 58):
        times = []
        for rep in range(2):
            ch = np.sort(rng.choice(H["n"], size=nsub, replace=False))
            idx = np.concatenate([np.arange(k * WIN, (k + 1) * WIN) for k in ch])
            Jsub = H["J"][np.ix_(idx, idx)]
            lost = sorted(rng.choice(nsub, size=int(round(0.3 * nsub)), replace=False).tolist())
            model = Model(Jsub, np.array(lost), 3e-4); model.O = np.array(lost)
            A = np.array([i for i in range(nsub) if i not in lost])
            times.append(time_design(model, nsub, A, 0.25, 8))
        res["scaling"][str(nsub)] = {k: float(np.median([t[k] for t in times])) for k in times[0]}
        print("n =", nsub, res["scaling"][str(nsub)], flush=True)
    json.dump(res, open(OUT / "step8_runtime.json", "w"), indent=1)
    for ds in ("hardanger", "hbta"):
        R = [v for k, v in res["design"].items() if k.startswith(ds)]
        print(ds, {k: f"{np.median([r[k] for r in R]):.3g} ({min(r[k] for r in R):.3g}-{max(r[k] for r in R):.3g})"
                   for k in ("greedy_s", "phase_pass_s", "weights_s", "apply_window_ms")})


if __name__ == "__main__":
    main()
