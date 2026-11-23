"""Section 14: robustness of a designed schedule when one more surviving node dies after the design.

Design (period 64, one burst per node, c-aware greedy + one phase sweep, as wake_cost_design.burst_greedy_c) for the
outage pattern O at q = 0.25 and c in (0, 8).  Then one more surviving node e fails:
  e = 'heaviest' : the survivor that the design gave the most samples (worst case for the design)
  e = random     : 3 random survivors (seeded)
Evaluated on the NEW lost set O' = O + {e} (realised NMSE on the test records, r_cs), same energy budget for the remaining
survivors A' = A - {e}:  E' = |A'| (m + c)
  stag          : staggered equal bursts on A' (median of 5 draws)
  design_old    : the schedule designed for O with node e removed (nothing re-allocated)
  design_new    : c-aware design redone for O' with budget E'
Usage: python robustness_design.py hardanger <axis> | hbta <pattern> | combine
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
from burst_design import MAIN, Model, WIN, burst_mask, joint_cov  # noqa: E402
from wake_cost_design import burst_phase_refine, evaluate  # noqa: E402

Q, C_VALUES = 0.25, (0, 8)


def design(model, n, A, c, rng):
    """c-aware one-burst greedy (the fast implementation of period_design.greedy_period with P = 64, identical moves to
    wake_cost_design.greedy_energy in burst mode) followed by one phase sweep."""
    from period_design import greedy_period
    m = max(1, int(round(Q * WIN))); g = greedy_period(model, n, A, c, len(A) * (m + c), WIN)
    return burst_phase_refine(model, n, A, g, rng)


def run(J, n, O, nug, test_sets, tag, t0):
    m = max(1, int(round(Q * WIN))); out = {}
    A = np.array([i for i in range(n) if i not in O])
    for c in C_VALUES:
        rng = np.random.default_rng(13)
        base = Model(J, np.array(O), nug); base.O = np.array(O)
        sched = design(base, n, A, c, rng)
        heaviest = int(A[np.argmax(sched[A].sum(axis=1))])
        extra = {"heaviest": heaviest}
        for k, e in enumerate(np.random.default_rng(99).choice([a for a in A if a != heaviest], size=3, replace=False)):
            extra[f"random{k}"] = int(e)
        cell = {}
        for lab, e in extra.items():
            O2 = sorted(list(O) + [e]); A2 = np.array([i for i in range(n) if i not in O2])
            mod = Model(J, np.array(O2), nug); mod.O = np.array(O2)
            old = sched.copy(); old[e] = False
            st = [evaluate(mod, burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A2}), A2, c, test_sets) for _ in range(5)]
            res = {"stag": {k: float(np.median([s[k] for s in st])) for k in st[0]},
                   "design_old": evaluate(mod, old, A2, c, test_sets),
                   "design_new": evaluate(mod, design(mod, n, A2, c, rng), A2, c, test_sets),
                   "extra_node": e, "extra_node_samples_in_old_design": int(sched[e].sum())}
            cell[lab] = res
            k0 = list(test_sets)[0]
            print(f"[{tag} c={c} {lab} (node {e}, {res['extra_node_samples_in_old_design']} samples) {time.time() - t0:5.0f}s] "
                  f"stag={res['stag'][f'nmse_{k0}']:.4f} old={res['design_old'][f'nmse_{k0}']:.4f} new={res['design_new'][f'nmse_{k0}']:.4f}", flush=True)
        out[f"c{c}"] = cell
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
    res = {p: run(J, n, lost, 1e-6, test, f"hardanger {axis} {p}", t0) for p, lost in pats.items()}
    (RES / "robust_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "robust_parts" / f"hardanger_{axis}.json", "w"), indent=1)


def hbta(pname: str) -> None:
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    res = {pname: run(J, n, list(pats[pname]), 3e-4, test, f"hbta {pname}", t0)}
    (RES / "robust_parts").mkdir(exist_ok=True)
    json.dump(res, open(RES / "robust_parts" / f"hbta_{pname}.json", "w"), indent=1)


def combine() -> None:
    lines = ["| Dataset (test) | c | extra loss | cells | old design / new design | stag / old design | stag / new design | old design better than stag |",
             "|---|---|---|---|---|---|---|---|"]
    rows = []
    for f in sorted((RES / "robust_parts").glob("*.json")):
        r = json.load(open(f)); labs = ["storm"] if f.stem.startswith("hardanger") else ["NM", "SM"]
        for pname, cells in r.items():
            for c, cell in cells.items():
                for kind, d in cell.items():
                    for lab in labs:
                        rows.append(dict(ds=f.stem.split("_")[0], test=lab, c=int(c[1:]), kind="heaviest" if kind == "heaviest" else "random",
                                         stag=d["stag"][f"nmse_{lab}"], old=d["design_old"][f"nmse_{lab}"], new=d["design_new"][f"nmse_{lab}"]))
    for ds, lab in (("hardanger", "storm"), ("hbta", "NM"), ("hbta", "SM")):
        for c in C_VALUES:
            for kind in ("heaviest", "random"):
                R = [r for r in rows if r["ds"] == ds and r["test"] == lab and r["c"] == c and r["kind"] == kind]
                if not R:
                    continue
                f = lambda a, b: f"{np.median([r[a] / r[b] for r in R]):.2f}× ({min(r[a] / r[b] for r in R):.2f}–{max(r[a] / r[b] for r in R):.2f})"  # noqa: E731
                lines.append(f"| {ds} ({lab}) | {c} | {kind} | {len(R)} | {f('old', 'new')} | {f('stag', 'old')} | {f('stag', 'new')} | {sum(r['old'] < r['stag'] for r in R)}/{len(R)} |")
    txt = "\n".join(lines); print(txt)
    (RES / "robustness_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2])
    else:
        combine()
