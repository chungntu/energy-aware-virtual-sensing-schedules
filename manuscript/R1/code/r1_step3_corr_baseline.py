"""R1 step 3 (R2.4): correlation-ranked node selection with equal, staggered bursts.

Rule (Reviewer 2): rank the survivors by how strongly they are correlated with the failed channels in the healthy
records, keep the k best, give them equal bursts at the same energy E_ref = |A| (m + c), staggered evenly over the
period (phase of the i-th kept node = i * 64 / k).  Burst length L = floor(E_ref / k) - c, or the whole period (no
wake-up) when E_ref / k >= 64.
Score of survivor a: sum over failed channels l of max over lags |tau| < 32 of rho_al(tau)^2, from the same healthy
lagged covariances used by the estimator ("lag"); a zero-lag variant ("zero") is also reported.
k is chosen in two ways: (i) oracle, the k with the lowest NMSE on the test records (favours the rule, as the
concentration rule of Table 3); (ii) predicted, the k with the lowest predicted error r_cs (usable before operation).
The design is burst_greedy_c of the submitted Table 3 (read from the original results, read only).
Output: R1/results/r1/step3_*.json
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from burst_design import WIN, burst_mask, realised
from r1_common import load_hardanger, load_hbta, make_model
from r1_paths import ORIG_RES, RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
C_VALUES = (0, 2, 8, 32)


def scores(J, n, A, O):
    """Lagged and zero-lag correlation scores of each survivor with the failed channels."""
    var = np.array([J[a * WIN, a * WIN] for a in range(n)])
    lag, zero = {}, {}
    for a in A:
        sl, sz = 0.0, 0.0
        for l in O:
            blk = J[a * WIN:(a + 1) * WIN, l * WIN:(l + 1) * WIN]            # cov(a at t_i, l at t_j)
            taus = [np.diag(blk, k) for k in range(-(WIN // 2) + 1, WIN // 2)]
            rho2 = np.array([np.mean(t) for t in taus]) ** 2 / (var[a] * var[l])
            sl += rho2.max(); sz += (blk[0, 0] ** 2) / (var[a] * var[l])
        lag[int(a)] = float(sl); zero[int(a)] = float(sz)
    return lag, zero


def k_grid(nA):
    return list(range(1, nA + 1)) if nA <= 16 else sorted({1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 22, 26, 30, 35, 40, nA} - {k for k in range(nA + 1, 100)})


def rule(model, n, A, q, c, score, test):
    m = int(round(q * WIN)); E = len(A) * (m + c); order = sorted(A, key=lambda a: -score[int(a)]); out = {}
    for k in k_grid(len(A)):
        L = WIN if E / k >= WIN else int(E // k) - c
        if L < 1:
            continue
        nodes = order[:k]
        msk = burst_mask(n, {int(a): (int(round(i * WIN / k)) % WIN, int(L)) for i, a in enumerate(nodes)})
        r, obs, K = model.gain(msk)
        out[k] = dict(k=k, L=int(L), r_cs=float(r), **{f"nmse_{lab}": float(np.median(realised(segs, obs, K, model.O))) for lab, segs in test.items()})
    return out


def summarize(cells, labs):
    res = {}
    for lab in labs:
        orc = min(cells.values(), key=lambda v: v[f"nmse_{lab}"])
        prd = min(cells.values(), key=lambda v: v["r_cs"])
        res[lab] = dict(oracle_k=orc["k"], oracle_nmse=orc[f"nmse_{lab}"], pred_k=prd["k"], pred_nmse=prd[f"nmse_{lab}"])
    return res


def main(argv):
    t0 = time.time()
    if argv[0] == "hardanger":
        D = load_hardanger(argv[1]); wk = json.load(open(ORIG_RES / "wake_parts" / f"hardanger_{argv[1]}.json")); res = {}
        for p, lost in D["pats"].items():
            model, A = make_model(D, lost); sl, sz = scores(D["J"], D["n"], A, lost)
            for q in (0.25, 0.1):
                for c in C_VALUES:
                    g = wk[f"{p}|{q}"][f"c{c}"]
                    cell = {}
                    for nm, sc in (("lag", sl), ("zero", sz)):
                        cells = rule(model, D["n"], A, q, c, sc, D["test"])
                        cell[nm] = dict(summary=summarize(cells, ["storm"]), by_k=cells)
                    cell["design_nmse"] = {"storm": g["burst_greedy_c"]["nmse_storm"]}; cell["stag_nmse"] = {"storm": g["burst_stag"]["nmse_storm"]}
                    cell["ranking_lag"] = [D["nodes"][a] for a in sorted(A, key=lambda a: -sl[int(a)])]
                    res[f"{p}|{q}|{c}"] = cell
                    s = cell["lag"]["summary"]["storm"]
                    print(f"[hardanger {argv[1]} {p} q={q} c={c} {time.time() - t0:4.0f}s] corr oracle k={s['oracle_k']} {s['oracle_nmse']:.4f} "
                          f"pred k={s['pred_k']} {s['pred_nmse']:.4f} | design {cell['design_nmse']['storm']:.4f} stag {cell['stag_nmse']['storm']:.4f}", flush=True)
        json.dump(res, open(OUT / f"step3_hardanger_{argv[1]}.json", "w"), indent=1)
    else:
        D = load_hbta(); p = argv[1]; q = float(argv[2]); lost = D["pats"][p]
        wk = json.load(open(ORIG_RES / "wake_parts" / f"hbta_{p}_{q}.json")); res = {}
        model, A = make_model(D, lost); sl, sz = scores(D["J"], D["n"], A, lost)
        for c in C_VALUES:
            g = wk[f"c{c}"]; cell = {}
            for nm, sc in (("lag", sl), ("zero", sz)):
                cells = rule(model, D["n"], A, q, c, sc, D["test"])
                cell[nm] = dict(summary=summarize(cells, ["NM", "SM"]), by_k=cells)
            cell["design_nmse"] = {lab: g["burst_greedy_c"][f"nmse_{lab}"] for lab in ("NM", "SM")}
            cell["stag_nmse"] = {lab: g["burst_stag"][f"nmse_{lab}"] for lab in ("NM", "SM")}
            res[f"{p}|{q}|{c}"] = cell
            s = cell["lag"]["summary"]
            print(f"[hbta {p} q={q} c={c} {time.time() - t0:4.0f}s] corr oracle NM {s['NM']['oracle_nmse']:.4f} SM {s['SM']['oracle_nmse']:.4f} "
                  f"| design NM {cell['design_nmse']['NM']:.4f} SM {cell['design_nmse']['SM']:.4f}", flush=True)
        json.dump(res, open(OUT / f"step3_hbta_{p}_{q}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
