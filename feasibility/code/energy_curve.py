"""Section 20 (05/10/2026): reconstruction error as a function of the energy budget, at a realistic wake-up cost c = 2.

For each failure pattern and each burst length m in M_VALUES (q = m/64), the budget is E = |A| (m + c) per 64-sample period
(energy model of section 11 with the accounting fix of section 19). Schedules at that budget:
  sync    : every survivor records the same burst of m samples
  stag    : equal bursts of m samples with random phases (median NMSE over five draws)
  design  : c-aware one-burst-per-node greedy (period_design.greedy_period, P = 64) + one phase sweep
The energy is reported as a fraction of continuous recording, E / (64 |A|).
Usage: python energy_curve.py hardanger <axis> | hbta <pattern> | run (all jobs in parallel) | combine
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
OUT = RES / "energy_parts"
sys.path.insert(0, str(HERE))
from burst_design import MAIN, Model, WIN, burst_mask, joint_cov  # noqa: E402
from period_design import greedy_period  # noqa: E402
from wake_cost_design import burst_phase_refine, evaluate  # noqa: E402

C = 2
M_VALUES = (3, 6, 10, 16, 24, 32)


def cell(model, n, A, test_sets, tag, t0):
    out = {}
    for m in M_VALUES:
        rng = np.random.default_rng(11)
        E = len(A) * (m + C)
        sync = evaluate(model, burst_mask(n, {a: (0, m) for a in A}), A, C, test_sets)
        st = [evaluate(model, burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A}), A, C, test_sets) for _ in range(5)]
        stag = {k: float(np.median([s[k] for s in st])) for k in st[0]}
        des = evaluate(model, burst_phase_refine(model, n, A, greedy_period(model, n, A, C, E, WIN), rng), A, C, test_sets)
        out[str(m)] = {"E": E, "E_frac": E / (WIN * len(A)), "sync": sync, "stag": stag, "design": des}
        lab = list(test_sets)[0]
        print(f"[{tag} m={m} {time.time() - t0:5.0f}s] E/E_cont={E / (WIN * len(A)):.3f}  sync {sync[f'nmse_{lab}']:.4f}  "
              f"stag {stag[f'nmse_{lab}']:.4f}  design {des[f'nmse_{lab}']:.4f} (energy {des['energy']:.0f}/{E})", flush=True)
    return out


def hardanger(axis):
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
    res = {}
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J, O, 1e-6); model.O = O
        res[pname] = cell(model, n, A, test, f"hardanger {axis} {pname}", t0)
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / f"hardanger_{axis}.json", "w"), indent=1)


def hbta(pname):
    t0 = time.time()
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    O = np.array(pats[pname]); A = np.array([i for i in range(n) if i not in pats[pname]]); model = Model(J, O, 3e-4); model.O = O
    res = {pname: cell(model, n, A, test, f"hbta {pname}", t0)}
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / f"hbta_{pname}.json", "w"), indent=1)


def run():
    jobs = [["hardanger", "y_lateral"], ["hardanger", "z_vertical"]] + [["hbta", p] for p in ("blob_k18", "deck_row", "random_k18", "side_wall")]
    env = dict(os.environ, OPENBLAS_NUM_THREADS="2", OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")
    (RES / "energy_logs").mkdir(exist_ok=True)

    def one(j):
        with open(RES / "energy_logs" / f"{'_'.join(j)}.txt", "w") as log:
            rc = subprocess.call([sys.executable, "-u", str(HERE / "energy_curve.py"), *j], stdout=log, stderr=subprocess.STDOUT, cwd=HERE, env=env)
        print(f"[{time.strftime('%H:%M:%S')}] {'OK ' if rc == 0 else 'ERR'} {' '.join(j)}", flush=True)
        return rc
    with ThreadPoolExecutor(6) as ex:
        rcs = list(ex.map(one, jobs))
    print("failed:", sum(r != 0 for r in rcs), flush=True)
    combine()


def saving(e_ref, err_ref, e_des, err_des):
    """Energy the design needs to reach the reference error (log-log interpolation); None if outside the design's range."""
    le, lr = np.log(e_des), np.log(err_des)
    order = np.argsort(le); le, lr = le[order], lr[order]
    target = np.log(err_ref)
    if target > lr.max() or target < lr.min():
        return None
    for k in range(len(le) - 1):
        a, b = lr[k], lr[k + 1]
        if (a - target) * (b - target) <= 0 and a != b:
            return float(np.exp(le[k] + (target - a) * (le[k + 1] - le[k]) / (b - a)))
    return None


def combine():
    rows = []
    for f in sorted(OUT.glob("*.json")):
        ds = "hardanger" if f.stem.startswith("hardanger") else "hbta"
        for pname, cellres in json.load(open(f)).items():
            labs = ["storm"] if ds == "hardanger" else ["NM", "SM"]
            for lab in labs:
                ms = sorted(cellres, key=int)
                E = np.array([cellres[m]["E_frac"] for m in ms])
                st = np.array([cellres[m]["stag"][f"nmse_{lab}"] for m in ms])
                de = np.array([cellres[m]["design"][f"nmse_{lab}"] for m in ms])
                for k, m in enumerate(ms):
                    e_need = saving(E[k], st[k], E, de)
                    rows.append(dict(ds=ds, test=lab, key=f"{f.stem}|{pname}", m=int(m), E_frac=float(E[k]),
                                     stag=float(st[k]), design=float(de[k]), sync=float(cellres[m]["sync"][f"nmse_{lab}"]),
                                     design_energy_for_stag_error=e_need, saving=None if e_need is None else 1 - e_need / E[k]))
    json.dump(rows, open(RES / "energy_curve_rows.json", "w"), indent=1)
    lines = ["| Data | m (q) | E / E_cont | NMSE sync | NMSE staggered | NMSE design | energy saving of design at the staggered error (median, range) |",
             "|---|---|---|---|---|---|---|"]
    for ds, lab, name in (("hardanger", "storm", "Hardanger"), ("hbta", "NM", "HBTA NM"), ("hbta", "SM", "HBTA SM")):
        for m in M_VALUES:
            R = [r for r in rows if r["ds"] == ds and r["test"] == lab and r["m"] == m]
            if not R:
                continue
            sv = [r["saving"] for r in R if r["saving"] is not None]
            sv_s = f"{np.median(sv) * 100:.0f}% ({min(sv) * 100:.0f}–{max(sv) * 100:.0f}%), {len(sv)}/{len(R)} cells" if sv else "–"
            lines.append(f"| {name} | {m} ({m / 64:.2f}) | {np.median([r['E_frac'] for r in R]):.3f} | {np.median([r['sync'] for r in R]):.4f} | "
                         f"{np.median([r['stag'] for r in R]):.4f} | {np.median([r['design'] for r in R]):.4f} | {sv_s} |")
    txt = "\n".join(lines); print(txt)
    (RES / "energy_curve_summary.md").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(sys.argv[2])
    elif sys.argv[1] == "hbta":
        hbta(sys.argv[2])
    elif sys.argv[1] == "run":
        run()
    else:
        combine()
