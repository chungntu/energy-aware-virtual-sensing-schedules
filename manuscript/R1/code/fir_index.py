"""Multi-lag a priori recoverability index and FIR reconstruction on the full pattern sets.

Healthy lagged covariances C(tau) = E[y(t) y(t+tau)^T], tau = -2L..2L, are computed once per
dataset/axis.  For an outage pattern (O, A) the FIR normal equations are block-Toeplitz slices
of C, so each pattern costs one linear solve:
    XtX[(tau,i),(sig,j)] = C(sig - tau)[A_i, A_j],   XtY[(tau,i), o] = C(-tau)[A_i, O_o],   YtY = C(0)[O, O]
    W = (XtX + ridge)^-1 XtY,   r_lag = tr(YtY - XtY^T W) / tr(YtY)
Realised FIR NMSE on blind test records, zero-lag r0/NMSE for reference.
Usage: python fir_index.py hardanger | route345 | hbta
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recoverability_core import build_patterns_generic, cond_gauss, recoverability_index, shrink_cov  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wiener"
NINA = [0, 1, 3, 4, 14, 15, 18, 19]
LAM = 1e-3


def lagged_cov(Ys, L):
    """C[tau + 2L] = E[y(t) y(t+tau)^T] pooled over records, tau = -2L..2L."""
    n = Ys[0].shape[0]
    C = np.zeros((4 * L + 1, n, n))
    count = 0
    for Y in Ys:
        T = Y.shape[1]
        for tau in range(-2 * L, 2 * L + 1):
            if tau >= 0:
                C[tau + 2 * L] += Y[:, : T - tau] @ Y[:, tau:].T
            else:
                C[tau + 2 * L] += Y[:, -tau:] @ Y[:, : T + tau].T
        count += T - 2 * L
    return C / count


def fir_from_cov(C, L, A, O):
    m, taus = len(A), list(range(-L, L + 1))
    d = m * len(taus)
    XtX = np.zeros((d, d)); XtY = np.zeros((d, len(O)))
    for a, tau in enumerate(taus):
        for b, sig in enumerate(taus):
            XtX[a * m:(a + 1) * m, b * m:(b + 1) * m] = C[(sig - tau) + 2 * L][np.ix_(A, A)]
        XtY[a * m:(a + 1) * m] = C[(-tau) + 2 * L][np.ix_(A, O)]
    YtY = C[2 * L][np.ix_(O, O)]
    XtX_r = XtX + LAM * np.trace(XtX) / d * np.eye(d)
    W = np.linalg.solve(XtX_r, XtY)
    # exact in-sample residual of the (ridge-regularised) W: full quadratic form, valid for any W
    resid = YtY - XtY.T @ W - W.T @ XtY + W.T @ XtX @ W
    r_lag = float(np.trace(resid) / np.trace(YtY))
    return W, max(r_lag, 0.0)


def lagged(YA, L):
    T = YA.shape[1]
    return np.concatenate([YA[:, L + tau: T - L + tau] for tau in range(-L, L + 1)], axis=0).T


def evaluate(name, train, test, patterns, L, n):
    C = lagged_cov(train, L)
    S0 = shrink_cov(C[2 * L])
    rows = []
    for p in patterns:
        O = np.array(p["lost"]); A = np.array([i for i in range(n) if i not in p["lost"]])
        W, r_lag = fir_from_cov(C, L, A, O)
        W0 = cond_gauss(S0, O, A)
        e0, ef = [], []
        for Y in test:
            Yo = Y[O][:, L: Y.shape[1] - L].T
            ef.append(np.sum((Yo - lagged(Y[A], L) @ W) ** 2) / np.sum(Yo ** 2))
            e0.append(np.sum((Y[O] - W0 @ Y[A]) ** 2) / np.sum(Y[O] ** 2))
        rows.append(dict(family=p["family"], k=p["k"], lost=p["lost"], r0=recoverability_index(S0, O, A), r_lag=r_lag,
                         zero_lag=float(np.median(e0)), fir=float(np.median(ef))))
    from scipy.stats import spearmanr
    r0 = np.array([r["r0"] for r in rows]); rl = np.array([r["r_lag"] for r in rows]); e0 = np.array([r["zero_lag"] for r in rows]); ef = np.array([r["fir"] for r in rows])
    st = dict(L=L, n_patterns=len(rows), spearman_r0_zero_lag=float(spearmanr(r0, e0).statistic), spearman_rlag_fir=float(spearmanr(rl, ef).statistic),
              spearman_r0_fir=float(spearmanr(r0, ef).statistic), median_zero_lag=float(np.median(e0)), median_fir=float(np.median(ef)),
              median_r0=float(np.median(r0)), median_rlag=float(np.median(rl)), median_ratio_fir_over_rlag=float(np.median(ef / np.maximum(rl, 1e-6))))
    rand = [r for r in rows if r["family"].startswith("random")]; clus = [r for r in rows if not r["family"].startswith("random") and "real" not in r["family"]]
    if rand and clus:
        st["fir_clustered_over_random"] = float(np.median([r["fir"] for r in clus]) / np.median([r["fir"] for r in rand]))
    print(f"== {name}: " + ", ".join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in st.items()), flush=True)
    for fam in sorted({r["family"] for r in rows}):
        sel = [r for r in rows if r["family"] == fam]
        print(f"   {fam:16s} n={len(sel):3d} r0={np.median([r['r0'] for r in sel]):.3f} r_lag={np.median([r['r_lag'] for r in sel]):.4f} zero-lag={np.median([r['zero_lag'] for r in sel]):.3f} FIR={np.median([r['fir'] for r in sel]):.4f}")
    return dict(stats=st, rows=rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1]
    out = {}
    if which == "hardanger":
        c = dict(np.load(__import__("r1_paths").ORIG_DATA / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
        Y, present, src, nodes = c["Y"], c["present"], c["source"], list(c["nodes"])
        Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = len(nodes)
        tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
        stations = {}
        for i, nm in enumerate(nodes):
            stations.setdefault(nm.split()[0], []).append(i)
        sides = [[i for i, nm in enumerate(nodes) if nm.endswith("East")], [i for i, nm in enumerate(nodes) if nm.endswith("Vest")]]
        pats = build_patterns_generic(xy, ks=(4, 8, 12), n_random=60, rng=np.random.default_rng(1310),
                                      lines={"station_line": list(stations.values()), "side": sides}, extra={"nina_real": NINA})
        for ax, name in ((0, "y_lateral"), (1, "z_vertical")):
            out[name] = evaluate(f"Hardanger {name}", [Y[r, :, ax] for r in tr], [Y[r, :, ax] for r in te], pats, 16, n)
    elif which == "route345":
        import run_route345
        xy, names, recs = run_route345.load(); n = len(names); xs, ys = np.unique(xy[:, 0]), np.unique(xy[:, 1])
        pats = build_patterns_generic(xy, ks=(3, 6, 9, 12, 15), n_random=40, rng=np.random.default_rng(345),
                                      lines={"station_line": [[i for i in range(n) if xy[i, 0] == x] for x in xs], "stringer_line": [[i for i in range(n) if xy[i, 1] == y] for y in ys]})
        tr = [r for r in recs if r["state"].startswith("baseline")]; te = [r for r in recs if r["state"].startswith("damage")]
        for ax in ("y", "z"):
            out[ax] = evaluate(f"Route 345 {ax} (damage split)", [r["Y"][ax] for r in tr], [r["Y"][ax] for r in te], pats, 8, n)
    elif which == "hbta":
        import run_hbta
        xyz, names, recs = run_hbta.load("z"); n = len(names); deck = [i for i, s in enumerate(names) if s.startswith("AL")]
        lines = {"station_line": [[i for i in deck if xyz[i, 0] == x] for x in np.unique(xyz[deck, 0])],
                 "stringer_line": [[i for i in deck if abs(xyz[i, 1] - y) < 1e-6] for y in np.unique(xyz[deck, 1])]}
        pats = build_patterns_generic(xyz, ks=(18,), n_random=20, rng=np.random.default_rng(5), lines=lines)
        pats = [p for p in pats if p["family"] != "blob_k18"] + [p for p in pats if p["family"] == "blob_k18"][:20]
        out["z"] = evaluate("HBTA z (damage split)", [r["Y"] for r in recs if r["state"] == "UDS"], [r["Y"] for r in recs if r["state"] != "UDS"], pats, 8, n)
    json.dump(out, open(OUT / f"fir_index_{which}.json", "w"), indent=1)
    print("done")


if __name__ == "__main__":
    main()
