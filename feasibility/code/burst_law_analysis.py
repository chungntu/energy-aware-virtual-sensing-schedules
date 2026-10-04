"""Section 17: is there a simple law behind 'few nodes, long bursts'?

Hypothesis (marginal value theorem, Charnov 1976): a burst of length L on node a costs L + c and reduces the expected
error of the lost samples by g_a(L), which saturates because consecutive samples are correlated.  The best burst length
maximises the gain per unit energy, L*_a(c) = argmax_L g_a(L) / (L + c)  (tangent from (-c, 0) to g_a).  For
g = A (1 - exp(-L / tau)):  L* ~ sqrt(2 c tau) for c << tau,  L* ~ tau ln(c / tau) for c >> tau.  Periods longer than
the 64-sample window can only help when L* would exceed 64.
This script, per structure and outage pattern:
  1. single-node gain curves g_a(L), L = 1..64, centred burst grown alternately right/left, from the prior (healthy) J,
     on the sub-matrix (lost samples + the node's window) - exact for the trace of the lost-sample posterior;
     fit tau_a of A (1 - exp(-L / tau)); predicted L*_a(c) = argmax g_a(L) / (L + c)
  2. re-runs the c-aware one-burst greedy (period_design.greedy_period, P = 64, budget |A| (m + c), as in section 11) and
     records the burst length of every active node, the number of active nodes, and how many nodes record the FULL period
     (an accounting check: the energy model charges a continuously recording node one wake-up per period)
Usage: python burst_law_analysis.py hardanger <axis> | hbta <pattern> | combine
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
from burst_design import MAIN, Model, WIN, joint_cov  # noqa: E402
from period_design import greedy_period  # noqa: E402

C_VALUES = (0, 2, 8, 32)
QS = (0.25, 0.1)


def gain_curve(J, lost, a, jit, tr0):
    """Fraction of the prior lost-sample trace removed by a centred burst of length L on node a, L = 1..64."""
    order = []
    lo, hi = WIN // 2 - 1, WIN // 2
    while len(order) < WIN:
        if hi < WIN:
            order.append(hi); hi += 1
        if lo >= 0 and len(order) < WIN:
            order.append(lo); lo -= 1
    slots = np.array([a * WIN + t for t in order])
    idx = np.concatenate([lost, slots]); nl = len(lost)
    S = J[np.ix_(idx, idx)].copy(); g = np.zeros(WIN); acc = 0.0
    for k in range(WIN):
        j = nl + k; s = S[:, j].copy(); d = s[j] + jit
        acc += float(s[:nl] @ s[:nl]) / d
        S -= np.outer(s, s) / d
        g[k] = acc / tr0
    return g


def sat(L, A, tau):
    return A * (1 - np.exp(-L / tau))


def analyse(J, n, O, nug, tag, t0):
    O = np.array(O); A = np.array([i for i in range(n) if i not in O])
    model = Model(J, O, nug); model.O = O
    lost = model.lost; jit = model.jit; tr0 = model.tr
    L = np.arange(1, WIN + 1)
    curves, taus, Lstar = {}, {}, {}
    for a in A:
        g = gain_curve(J, lost, int(a), jit, tr0); curves[int(a)] = g.tolist()
        try:
            (Aa, ta), _ = curve_fit(sat, L, g, p0=(g[-1] * 1.2, 16.0), bounds=([0, 0.1], [10, 1e4]), maxfev=20000)
        except RuntimeError:
            ta = float("nan")
        taus[int(a)] = float(ta)
        Lstar[int(a)] = {str(c): int(L[np.argmax(g / (L + c))]) for c in C_VALUES}
    tau_med = float(np.nanmedian(list(taus.values())))
    out = dict(tau_median=tau_med, tau=taus, Lstar=Lstar, curves=curves, designs={})
    for q in QS:
        m = max(1, int(round(q * WIN)))
        for c in C_VALUES:
            sched = greedy_period(model, n, A, c, len(A) * (m + c), WIN)
            lens = [int(sched[a].sum()) for a in A]
            act = [x for x in lens if x > 0]
            out["designs"][f"q{q}_c{c}"] = dict(lengths=lens, active=len(act), median_len=float(np.median(act)) if act else 0.0,
                                                mean_len=float(np.mean(act)) if act else 0.0, full_period=int(sum(x == WIN for x in act)),
                                                Lstar_pred_median=float(np.median([Lstar[int(a)][str(c)] for a in A])),
                                                Lstar_pred_active_median=float(np.median([Lstar[int(a)][str(c)] for a, x in zip(A, lens) if x > 0])) if act else 0.0)
            d = out["designs"][f"q{q}_c{c}"]
            print(f"[{tag} {time.time() - t0:5.0f}s] q={q} c={c}: active {d['active']}/{len(A)}, burst median {d['median_len']:.0f} "
                  f"(mean {d['mean_len']:.1f}), full-period {d['full_period']}; predicted L* median (all / active) "
                  f"{d['Lstar_pred_median']:.0f} / {d['Lstar_pred_active_median']:.0f}; tau median {tau_med:.1f}", flush=True)
    return out


def hardanger(axis: str) -> None:
    from fir_index import lagged_cov
    from recoverability_core import build_patterns_generic
    t0 = time.time(); ax = {"y_lateral": 0, "z_vertical": 1}[axis]
    c_ = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c_["Y"], c_["present"], c_["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c_["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, ax] for r in tr], WIN // 2), n)
    pats = {"nina_real": [0, 1, 3, 4, 14, 15, 18, 19], "one_side_east": [0, 3, 5, 7, 9, 11, 13, 14]}
    pats["random_0"] = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"][0]["lost"]
    res = {p: analyse(J, n, lost, 1e-6, f"hardanger {axis} {p}", t0) for p, lost in pats.items()}
    (RES / "law_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "law_parts" / f"hardanger_{axis}.json", "w"))


def hbta(pname: str) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True); pats = z["pats"][0]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], 58)
    res = {pname: analyse(J, 58, list(pats[pname]), 3e-4, f"hbta {pname}", t0)}
    (RES / "law_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "law_parts" / f"hbta_{pname}.json", "w"))


def combine() -> None:
    lines = ["| Dataset | Pattern | tau median (samples) | tau (s) | q | c | active nodes | burst median (designed) | L* predicted (median over active nodes) | full-period nodes |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for f in sorted((RES / "law_parts").glob("*.json")):
        fs = 2.0 if f.stem.startswith("hardanger") else 100.0
        for p, d in json.load(open(f)).items():
            for key, x in d["designs"].items():
                q, c = key.split("_"); rows.append((f.stem, p, d["tau_median"], d["tau_median"] / fs, float(q[1:]), int(c[1:]), x))
    for st, p, tau, taus, q, c, x in rows:
        lines.append(f"| {st} | {p} | {tau:.1f} | {taus:.2f} | {q} | {c} | {x['active']}/{len(x['lengths'])} | {x['median_len']:.0f} | {x['Lstar_pred_active_median']:.0f} | {x['full_period']} |")
    # agreement summary
    obs = np.array([x["median_len"] for *_, x in rows if x["active"] > 0]); pred = np.array([x["Lstar_pred_active_median"] for *_, x in rows if x["active"] > 0])
    from scipy.stats import spearmanr
    lines.append(f"\nSpearman(predicted L*, designed median burst) over {len(obs)} cells = {spearmanr(pred, obs).statistic:.3f}; "
                 f"median ratio designed / predicted = {np.median(obs / np.maximum(pred, 1)):.2f}")
    txt = "\n".join(lines); print(txt)
    (RES / "burst_law_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2])
    else:
        combine()
