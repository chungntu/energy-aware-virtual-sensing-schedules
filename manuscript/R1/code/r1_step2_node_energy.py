"""R1 step 2 (R2.2): energy of each node under the designed schedules, and rotation of the heavy roles.

load                 : per-node energy of the c-aware one-burst design (period 64) in every case of Table 3
                       (Hardanger 2 axes x 3 patterns x 2 q, HBTA 4 patterns x 2 q; c in 0, 2, 8, 32).
                       Staggered share per node = m + c.  Reports max / share, number of active nodes, number of nodes
                       that carry half of the energy.
life hardanger <axis> | life hbta <pattern> <q>
                     : battery simulation.  Every survivor starts with the same battery; time is in units of the
                       staggered lifetime (staggered nodes all spend m + c per period and run out together at t = 1).
                       fixed    : the design used throughout (no rotation); first node runs out at t = share / max e_a.
                       rotation : redesigned every epoch dt with ranking weight 1 / b_a (b_a = remaining battery fraction)
                                  and per-node cap b_a / dt * share, so no node can run out inside an epoch unless the
                                  schedule needs all of it.  Network budget alpha * E_ref per period, alpha in ALPHAS.
                       Output per epoch: predicted error and realised NMSE; T1 = time at which the first node runs out.
No phase refinement in this experiment (the same greedy for all design variants); staggered = median of 5 random draws.
Output: R1/results/r1/step2_*.json
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from burst_design import WIN, burst_mask, realised
from r1_common import greedy_weighted, load_hardanger, load_hbta, make_model, node_energy
from r1_paths import RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
C_ALL = (0, 2, 8, 32)
C_LIFE = (2, 8)
ALPHAS = (1.0, 0.8, 0.65, 0.5)


def load_stats(e, share):
    v = np.array(sorted(e.values(), reverse=True)); tot = v.sum()
    half = int(np.searchsorted(np.cumsum(v), 0.5 * tot) + 1)
    return dict(max_over_share=float(v[0] / share), active=int((v > 0).sum()), survivors=len(v),
                nodes_for_half=half, energy_total=float(tot))


def run_load():
    rows = []
    for axis in ("y_lateral", "z_vertical"):
        D = load_hardanger(axis)
        for p, lost in D["pats"].items():
            model, A = make_model(D, lost)
            for q in (0.25, 0.1):
                m = int(round(q * WIN))
                for c in C_ALL:
                    M = greedy_weighted(model, D["n"], A, c, len(A) * (m + c)); e = node_energy(M, A, c)
                    rows.append(dict(data="hardanger", case=f"{axis}|{p}|{q}", c=c, share=m + c,
                                     per_node={D["nodes"][a]: e[a] for a in e}, **load_stats(e, m + c)))
                    print(rows[-1]["case"], c, {k: rows[-1][k] for k in ("max_over_share", "active", "nodes_for_half")}, flush=True)
    D = load_hbta()
    for p, lost in D["pats"].items():
        model, A = make_model(D, lost)
        for q in (0.25, 0.1):
            m = int(round(q * WIN))
            for c in C_ALL:
                M = greedy_weighted(model, D["n"], A, c, len(A) * (m + c)); e = node_energy(M, A, c)
                rows.append(dict(data="hbta", case=f"{p}|{q}", c=c, share=m + c, per_node={str(a): e[a] for a in e}, **load_stats(e, m + c)))
                print(rows[-1]["case"], c, {k: rows[-1][k] for k in ("max_over_share", "active", "nodes_for_half")}, flush=True)
    json.dump(rows, open(OUT / "step2_load.json", "w"), indent=1)


def evaluate(model, mask, test):
    r, obs, K = model.gain(mask)
    return float(r), {lab: float(np.median(realised(segs, obs, K, model.O))) for lab, segs in test.items()}


def life_cell(D, lost, q, c, dt, tag, t0):
    model, A = make_model(D, lost); n = D["n"]; m = int(round(q * WIN)); share = m + c; E_ref = len(A) * share
    rng = np.random.default_rng(11); out = dict(q=q, c=c, share=share, dt=dt)
    st = [evaluate(model, burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A}), D["test"]) for _ in range(5)]
    out["staggered"] = dict(T1=1.0, rcs=float(np.median([s[0] for s in st])),
                            nmse={lab: float(np.median([s[1][lab] for s in st])) for lab in D["test"]})
    M = greedy_weighted(model, n, A, c, E_ref); e = node_energy(M, A, c); r, nm = evaluate(model, M, D["test"])
    out["fixed"] = dict(T1=float(share / max(e.values())), rcs=r, nmse=nm, max_over_share=float(max(e.values()) / share))
    out["rotation"] = {}
    for alpha in ALPHAS:
        b = {int(a): 1.0 for a in A}; t = 0.0; ep = []
        while t < 3.0:
            w = {a: 1.0 / max(b[a], 1e-9) for a in b}
            cap = {a: max(b[a], 0.0) / dt * share for a in b}
            M = greedy_weighted(model, n, A, c, alpha * E_ref, w=w, cap=cap); e = node_energy(M, A, c)
            if sum(e.values()) <= 0:
                break
            r, nm = evaluate(model, M, D["test"])
            # time this schedule can run before a node is empty (at most dt)
            run = min([dt] + [b[a] / (e[a] / share) for a in b if e[a] > 0])
            for a in b:
                b[a] -= e[a] / share * run
            ep.append(dict(t=t, dur=run, rcs=r, nmse=nm, energy=float(sum(e.values())), active=int(sum(v > 0 for v in e.values()))))
            t += run
            if min(b.values()) <= 1e-9:
                break
        dur = np.array([x["dur"] for x in ep])
        avg = {lab: float(np.sum(dur * np.array([x["nmse"][lab] for x in ep])) / dur.sum()) for lab in D["test"]}
        out["rotation"][str(alpha)] = dict(T1=float(t), nmse_time_avg=avg, rcs_time_avg=float(np.sum(dur * np.array([x["rcs"] for x in ep])) / dur.sum()),
                                           epochs=ep)
        print(f"[{tag} q={q} c={c} a={alpha} {time.time() - t0:5.0f}s] T1={t:.2f} avg={avg} | stag={out['staggered']['nmse']} "
              f"fixed T1={out['fixed']['T1']:.2f} {out['fixed']['nmse']}", flush=True)
    return out


def run_life(argv):
    t0 = time.time()
    if argv[0] == "hardanger":
        D = load_hardanger(argv[1]); res = {}
        for p, lost in D["pats"].items():
            for q in (0.25, 0.1):
                for c in C_LIFE:
                    res[f"{p}|{q}|{c}"] = life_cell(D, lost, q, c, 0.05, f"hardanger {argv[1]} {p}", t0)
        json.dump(res, open(OUT / f"step2_life_hardanger_{argv[1]}.json", "w"), indent=1)
    else:
        global ALPHAS
        ALPHAS = (1.0, 0.8, 0.65)                               # HBTA designs are ~30x slower; three budgets suffice
        D = load_hbta(); p = argv[1]; q = float(argv[2]); res = {}
        for c in C_LIFE:
            res[f"{p}|{q}|{c}"] = life_cell(D, D["pats"][p], q, c, 0.1, f"hbta {p}", t0)
        json.dump(res, open(OUT / f"step2_life_hbta_{p}_{q}.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "load":
        run_load()
    else:
        run_life(sys.argv[2:])
