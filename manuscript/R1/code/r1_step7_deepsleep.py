"""R1 step 7 (R1.5): deep sleep at 100 Hz, wake-up cost c = 90 and 200 (HBTA).

At such costs a period of 64 samples is meaningless (one wake-up costs more than recording the whole period), so the
schedules use long periods P in PERIODS (2.56-20.5 s).  Reference (as in a plain deep-sleep duty cycle): every survivor
records one burst of q P samples per period, budget E = |A| (q P + c) per period.
  synchronised : all bursts start together
  staggered    : random phases (median of 5 draws)
  design       : greedy design on whole estimator windows: a node records whole 64-sample windows, one contiguous
                 (circular) run of windows per period.  Opening a run of b windows (b in 1, 2, 4) costs 64 b + c,
                 extending a run by one window costs 64, and completing the period removes the wake-up (cost 64 - c).
                 The windows are estimated independently, so the gain of a block is the sum of the window gains and
                 only the window that changed needs new gains.  Moves are ranked by gain per unit energy.
Errors with the paper's estimator (64-sample windows), on the 16 damaged P2 segments.
Usage: python r1_step7_deepsleep.py <pattern>   | combine
Output: R1/results/r1/step7_<pattern>.json, step7_summary.json
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from burst_design import WIN
from period_design import evaluate, period_mask
from r1_common import load_hbta, make_model
from r1_paths import RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
C_VALUES = (90, 200)
PERIODS = (256, 512, 1024, 2048)
QS = (0.25, 0.1)
BLOCKS = (1, 2, 4)


def window_greedy(model, n, A, c, budget, P):
    nW = P // WIN; lost = model.lost; jit = model.jit; Al = [int(a) for a in A]
    S = [model.J.copy() for _ in range(nW)]
    idx = {a: np.arange(a * WIN, (a + 1) * WIN) for a in Al}

    def gain(w, a):
        Sa = S[w][np.ix_(idx[a], idx[a])] + jit * np.eye(WIN); Sla = S[w][np.ix_(lost, idx[a])]
        return float(np.einsum("ij,ji->", Sla, np.linalg.solve(Sa, Sla.T)))

    G = np.array([[gain(w, a) for a in Al] for w in range(nW)])            # nW x |A|
    run = {a: None for a in Al}                                            # (start window, length)
    on = np.zeros((len(Al), nW), bool); energy = 0.0

    def add(w, ai):
        a = Al[ai]; ix = idx[a]
        Sa = S[w][np.ix_(ix, ix)] + jit * np.eye(WIN); B = S[w][:, ix]
        S[w] -= B @ np.linalg.solve(Sa, B.T)
        on[ai, w] = True
        G[w] = [gain(w, b) if not on[bi, w] else 0.0 for bi, b in enumerate(Al)]

    while True:
        rem = budget - energy; best = None
        for ai, a in enumerate(Al):
            if run[a] is None:
                for b in BLOCKS:
                    cost = WIN * b + c
                    if b > nW or cost > rem + 1e-9:
                        continue
                    for s in range(nW):
                        ws = [(s + k) % nW for k in range(b)]
                        r = G[ws, ai].sum() / cost
                        if best is None or r > best[0]:
                            best = (r, ai, ws, cost)
            else:
                s, L = run[a]
                if L >= nW:
                    continue
                cost = WIN - c if L == nW - 1 else WIN
                if cost > rem + 1e-9:
                    continue
                for w in {(s - 1) % nW, (s + L) % nW}:
                    r = G[w, ai] / cost if cost > 0 else G[w, ai] * 1e12
                    if best is None or r > best[0]:
                        best = (r, ai, [w], cost)
        if best is None or best[0] <= 0:
            break
        _, ai, ws, cost = best; a = Al[ai]
        for w in ws:
            add(w, ai)
        if run[a] is None:
            run[a] = (ws[0], len(ws))
        else:
            s, L = run[a]; run[a] = ((s - 1) % nW, L + 1) if ws[0] == (s - 1) % nW else (s, L + 1)
        energy += cost
    sched = np.zeros((n, P), bool)
    for ai, a in enumerate(Al):
        for w in range(nW):
            if on[ai, w]:
                sched[a, w * WIN:(w + 1) * WIN] = True
    return sched, energy


def run(pname):
    t0 = time.time(); D = load_hbta(); n = D["n"]; model, A = make_model(D, D["pats"][pname]); res = {}
    for P in PERIODS:
        for q in QS:
            L = int(round(q * P))
            for c in C_VALUES:
                E = len(A) * (L + c); rng = np.random.default_rng(11); cell = dict(E=E, burst=L)
                cell["synchronised"] = evaluate(model, period_mask(n, P, {a: (0, L) for a in A}), A, c, P, D["test"])
                st = [evaluate(model, period_mask(n, P, {a: (int(rng.integers(P)), L) for a in A}), A, c, P, D["test"]) for _ in range(5)]
                cell["staggered"] = {k: float(np.median([s[k] for s in st])) for k in st[0]}
                sched, e = window_greedy(model, n, A, c, E, P)
                cell["design"] = evaluate(model, sched, A, c, P, D["test"]) | {"energy_period": e,
                    "continuous_nodes": int(sum(sched[a].all() for a in A))}
                res[f"P{P}|q{q}|c{c}"] = cell
                print(f"[{pname} P={P} q={q} c={c} {time.time() - t0:5.0f}s] NM sync {cell['synchronised']['nmse_NM']:.4f} "
                      f"stag {cell['staggered']['nmse_NM']:.4f} design {cell['design']['nmse_NM']:.4f} "
                      f"(active {cell['design']['active_nodes']}, continuous {cell['design']['continuous_nodes']}, E {e:.0f}/{E})", flush=True)
    json.dump(res, open(OUT / f"step7_{pname}.json", "w"), indent=1)


def combine():
    import glob
    rows = []
    for f in sorted(glob.glob(str(OUT / "step7_*.json"))):
        if f.endswith("summary.json"):
            continue
        for key, cell in json.load(open(f)).items():
            P, q, c = key.split("|")
            for lab in ("NM", "SM"):
                rows.append(dict(P=int(P[1:]), q=float(q[1:]), c=int(c[1:]), lab=lab, stag=cell["staggered"][f"nmse_{lab}"],
                                 sync=cell["synchronised"][f"nmse_{lab}"], des=cell["design"][f"nmse_{lab}"],
                                 active=cell["design"]["active_nodes"], cont=cell["design"]["continuous_nodes"]))
    out = {}
    print("| c | P | test | cases | staggered / design | synchronised / design | design better | design: active / continuous nodes |")
    for c in C_VALUES:
        for P in PERIODS:
            for lab in ("NM", "SM"):
                R = [r for r in rows if r["c"] == c and r["P"] == P and r["lab"] == lab]
                g = [r["stag"] / r["des"] for r in R]; gs = [r["sync"] / r["des"] for r in R]
                out[f"c{c}|P{P}|{lab}"] = dict(n=len(R), stag_over_design=float(np.median(g)), min=float(min(g)), max=float(max(g)),
                                               sync_over_design=float(np.median(gs)), wins=int(sum(x > 1 for x in g)),
                                               active=float(np.median([r["active"] for r in R])), continuous=float(np.median([r["cont"] for r in R])))
                o = out[f"c{c}|P{P}|{lab}"]
                print(f"| {c} | {P} | {lab} | {len(R)} | {o['stag_over_design']:.2f} ({o['min']:.2f}-{o['max']:.2f}) | {o['sync_over_design']:.2f} | "
                      f"{o['wins']}/{len(R)} | {o['active']:.0f} / {o['continuous']:.0f} |")
    json.dump(out, open(OUT / "step7_summary.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "combine":
        combine()
    else:
        run(sys.argv[1])
