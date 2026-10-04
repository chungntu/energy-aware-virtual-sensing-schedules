"""Step 1 after the feasibility test: choose the joint-Gaussian nugget by cross-validation on HEALTHY data only.

The nugget nu enters as  Soo + nu * mean(diag J) * I  (same definition as in feasibility_test.py / hbta_joint_test.py);
it plays the role of measurement noise + model mismatch.  No test (storm / damaged) record is touched.

  hbta      : 10 UDS records (100 Hz, vertical, 58 nodes); 4 outage patterns (random_k18, blob_k18, side_wall, deck_row)
              x q in (0.5, 0.25); 48 non-overlapping 64-sample windows spread over each held-out record.
  hardanger : 307 healthy records (2 Hz); 10 held-out records per fold; 5 outage patterns (Nina, one side, 3 random k=8)
              x q in (0.5, 0.25, 0.1); all 56 windows of each held-out record.
Fold schemes:
  record : hbta leave-one-record-out, hardanger 5-fold by record  (optimistic: the repetition of an HBTA test and
           neighbouring 30-min Hardanger records of the same storm stay in training)
  group  : hbta leave-one-excitation-group-out (P1_SM_Y, P1_SM_Z, P2_NM_Z, P2_SM_Y, P2_SM_Z; both repetitions out),
           hardanger leave-one-source-out (LowWind, StormTor, StormRoar, normal_2014_09)
Per-record lagged covariance sums are cached, so each fold's covariance equals fir_index.lagged_cov on its training records.
Two nugget rules are scored on the same eigendecomposition of Soo per window:
  fixed : nu (relative to the mean prior variance s), the same for every window
  snr   : nu_t = nu0 * s / e_w, e_w = mean square of the observed samples of the window, i.e. a fixed ABSOLUTE noise
          variance nu0 * s while the prior is rescaled to the window amplitude (low-amplitude windows get a larger nugget)
Score = pooled NMSE of the lost samples (sum of squared errors / sum of squared truth) per (fold, pattern, q);
the chosen value minimises the mean over (fold, pattern, q) of log pooled NMSE.
Usage: python cv_nugget.py hbta|hardanger [record|group]        (all folds sequentially)
       python cv_nugget.py prep hbta                              (cache lagged sums + UDS records for light fold processes)
       python cv_nugget.py fold hbta|hardanger record|group <k>    (one fold -> results/cv_parts/)
       python cv_nugget.py combine hbta|hardanger record|group     (gather parts, choose the nugget)
"""
from __future__ import annotations

import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np

MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from recoverability_core import build_patterns_generic  # noqa: E402

RES = Path(__file__).resolve().parents[1] / "results"
WIN = 64
L = WIN // 2
NUGGETS = np.array([1e-6, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1])
NINA = [0, 1, 3, 4, 14, 15, 18, 19]
ONESIDE = [0, 3, 5, 7, 9, 11, 13, 14]


def seed(*parts) -> int:
    return zlib.crc32("|".join(map(str, parts)).encode())


def lagged_sums(Y):
    """S[tau + 2L] = sum_t y(t) y(t+tau)^T over the overlap, tau = -2L..2L, and the count T - 2L (as in fir_index.lagged_cov)."""
    Y = np.asarray(Y, dtype=float); n, T = Y.shape
    S = np.zeros((4 * L + 1, n, n))
    for tau in range(0, 2 * L + 1):
        M = Y[:, : T - tau] @ Y[:, tau:].T
        S[tau + 2 * L] = M
        if tau:
            S[2 * L - tau] = M.T
    return S, T - 2 * L


def joint_cov(C, n):
    J = np.zeros((n * WIN, n * WIN))
    for a in range(WIN):
        for b in range(WIN):
            J[a::WIN, b::WIN] = C[(b - a) + 2 * L]
    return J


def random_mask(n, T, A, q, rng):
    keep = np.zeros((n, T), bool)
    keep[A] = rng.random((len(A), T)) < q
    for a in A:
        for w in range(0, T - WIN + 1, WIN):
            if keep[a, w:w + WIN].sum() < 4:
                keep[a, w + rng.choice(WIN, 4, replace=False)] = True
    return keep


def score_windows(J, Y, keep, O, starts):
    """Squared error of the lost samples for every nugget, fixed and SNR-aware rules (summed over windows), and the truth energy."""
    lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
    s = np.trace(J) / J.shape[0]
    err = np.zeros(len(NUGGETS)); err_snr = np.zeros(len(NUGGETS)); en = 0.0
    for w in starts:
        obs = np.flatnonzero(keep[:, w:w + WIN].reshape(-1))
        yv = Y[:, w:w + WIN].reshape(-1)
        lam, U = np.linalg.eigh(J[np.ix_(obs, obs)])
        b = U.T @ yv[obs]
        G = J[np.ix_(lost_idx, obs)] @ U
        t = yv[lost_idx]
        P = G @ (b[:, None] / (lam[:, None] + NUGGETS[None, :] * s))                 # |lost| x n_nuggets
        err += np.sum((P - t[:, None]) ** 2, axis=0)
        e_w = max(float(np.mean(yv[obs] ** 2)), 1e-12 * s)
        P = G @ (b[:, None] / (lam[:, None] + NUGGETS[None, :] * s * s / e_w))
        err_snr += np.sum((P - t[:, None]) ** 2, axis=0)
        en += float(t @ t)
    return err, err_snr, en


def hbta_patterns(xyz, names):
    deck = [i for i, s in enumerate(names) if s.startswith("AL")]
    pa = build_patterns_generic(xyz, ks=(18,), n_random=3, rng=np.random.default_rng(5))     # same patterns as hbta_joint_test
    wall = [i for i, s in enumerate(names) if s.startswith("AG") and xyz[i, 1] > 0]
    row = [i for i in deck if abs(xyz[i, 1] - np.unique(xyz[deck, 1])[0]) < 1e-6]
    return {"random_k18": [p for p in pa if p["family"] == "random_k18"][0]["lost"], "blob_k18": [p for p in pa if p["family"] == "blob_k18"][0]["lost"],
            "side_wall": wall, "deck_row": row}


def load_hardanger():
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    pats = {"nina_real": NINA, "one_side_east": ONESIDE}
    rnd = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"]
    for i in range(3):
        pats[f"random_{i}"] = rnd[i]["lost"]
    return n, pats, Y, tr, src


def build(dataset: str, scheme: str):
    """Returns n, pats, qs, axes, nwin, folds; each fold = (name, {axis: (S_sum, N)}, {axis: [held-out records]})."""
    if dataset == "hbta":
        z = np.load(RES / "cv_cache_hbta.npz", allow_pickle=True)
        S_r, N_r, recs, names, pats = z["S"], z["N"], list(z["recs"]), [str(x) for x in z["names"]], z["pats"].item()
        n = recs[0].shape[0]
        if scheme == "group":
            groups = {}
            for i, nm in enumerate(names):
                t = nm.split("_"); groups.setdefault(f"{t[1]}_{t[3]}_{t[4]}", []).append(i)
            idx_folds = [(f"lgo_{g}", idx) for g, idx in groups.items()]
        else:
            idx_folds = [(f"loo_{names[i]}", [i]) for i in range(len(recs))]
        folds = []
        for fname, idx in idx_folds:
            keepi = [i for i in range(len(recs)) if i not in idx]
            folds.append((fname, {"z": (S_r[keepi].sum(axis=0), N_r[keepi].sum())}, {"z": [recs[i] for i in idx]}))
        return n, pats, (0.5, 0.25), ("z",), 48, folds
    n, pats, Y, tr, src = load_hardanger()
    if scheme == "group":
        parts = [tr[src[tr] == g] for g in np.unique(src[tr])]; part_names = [str(g) for g in np.unique(src[tr])]
    else:
        rng = np.random.default_rng(seed("hardanger_folds")); perm = rng.permutation(tr); parts = np.array_split(perm, 5)
        part_names = [f"fold{k}" for k in range(5)]
    axes = ("y_lateral", "z_vertical")
    sums_ax = {ax: {int(r): lagged_sums(Y[r, :, ax_i]) for r in tr} for ax_i, ax in enumerate(axes)}
    folds = []
    for k, p in enumerate(parts):
        held = [int(r) for r in np.random.default_rng(seed("held", k)).choice(p, size=10, replace=False)]
        ex = set(int(r) for r in p)
        cov = {ax: (sum(v[0] for r, v in sums_ax[ax].items() if r not in ex), sum(v[1] for r, v in sums_ax[ax].items() if r not in ex)) for ax in axes}
        folds.append((part_names[k], cov, {ax: [Y[r, :, ax_i][:, :3584] for r in held] for ax_i, ax in enumerate(axes)}))
    return n, pats, (0.5, 0.25, 0.1), axes, None, folds


def run_fold(dataset, n, pats, qs, ax, nwin, fold, t0):
    fname, cov, held = fold
    S, N = cov[ax]; J = joint_cov(S / N, n)
    rows = []
    for pname, lost in pats.items():
        O = np.array(lost); A = np.array([i for i in range(n) if i not in lost])
        for q in qs:
            err = np.zeros(len(NUGGETS)); err_snr = np.zeros(len(NUGGETS)); en = 0.0
            for ri, Yh in enumerate(held[ax]):
                T = Yh.shape[1]
                rng = np.random.default_rng(seed(dataset, ax, fname, pname, q, ri))
                keep = random_mask(n, T, A, q, rng)
                all_starts = np.arange(0, T - WIN + 1, WIN)
                starts = all_starts if nwin is None else all_starts[np.linspace(0, len(all_starts) - 1, nwin).astype(int)]
                e, es, t = score_windows(J, Yh, keep, O, starts)
                err += e; err_snr += es; en += t
            rows.append(dict(fold=fname, pattern=pname, q=q, nmse=(err / en).tolist(), nmse_snr=(err_snr / en).tolist()))
    print(f"[{dataset} {ax} {time.time() - t0:5.0f}s] {fname}: fixed " + " ".join(
        f"{r['pattern'][:8]}/q{r['q']}->{NUGGETS[int(np.argmin(r['nmse']))]:g}" for r in rows)
        + " | snr " + " ".join(f"{NUGGETS[int(np.argmin(r['nmse_snr']))]:g}" for r in rows), flush=True)
    return rows


def choose(rows, key, qs, pats):
    M = np.log(np.array([r[key] for r in rows]))
    score = M.mean(axis=0); ib = int(np.argmin(score))
    per_q = {str(q): float(NUGGETS[int(np.argmin(np.mean([np.log(r[key]) for r in rows if r["q"] == q], axis=0)))]) for q in qs}
    per_pat = {p: float(NUGGETS[int(np.argmin(np.mean([np.log(r[key]) for r in rows if r["pattern"] == p], axis=0)))]) for p in pats}
    folds = list(dict.fromkeys(r["fold"] for r in rows))
    per_fold, regret = {}, {}
    for f in folds:
        Mf = np.log(np.array([r[key] for r in rows if r["fold"] == f])).mean(axis=0)
        per_fold[f] = float(NUGGETS[int(np.argmin(Mf))])
        regret[f] = float(np.exp(Mf[ib] - Mf.min()))        # geometric-mean NMSE with the chosen value / with this fold's own best
    return dict(chosen=float(NUGGETS[ib]), per_q=per_q, per_pattern=per_pat, per_fold=per_fold, regret_per_fold=regret,
                geo_mean_rel_to_best=np.exp(score - score.min()).tolist(), geo_mean_abs=np.exp(score).tolist())


def summarise(dataset, scheme, rows_ax, qs, pats):
    out = {"nuggets": NUGGETS.tolist(), "cv_scheme": scheme}
    for ax, rows in rows_ax.items():
        fx, sn = choose(rows, "nmse", qs, pats), choose(rows, "nmse_snr", qs, pats)
        out[ax] = dict(fixed=fx, snr=sn, snr_vs_fixed_geo_mean=float(min(sn["geo_mean_abs"]) / min(fx["geo_mean_abs"])), rows=rows)
        for lab, d in (("fixed", fx), ("snr", sn)):
            print(f"== {dataset} {ax} [{lab}]: chosen {d['chosen']:g}; per fold {d['per_fold']}; regret per fold "
                  + ", ".join(f"{k}:{v:.2f}" for k, v in d["regret_per_fold"].items()) + f"; per q {d['per_q']}", flush=True)
            print(f"   geometric-mean NMSE relative to best [{lab}]: " + "  ".join(f"{v:g}:{r:.3f}" for v, r in zip(NUGGETS, d["geo_mean_rel_to_best"])), flush=True)
        print(f"   best SNR-aware / best fixed geometric-mean NMSE = {out[ax]['snr_vs_fixed_geo_mean']:.3f}", flush=True)
    json.dump(out, open(RES / f"cv_nugget_{dataset}_{scheme}.json", "w"), indent=1)


def main() -> None:
    RES.mkdir(parents=True, exist_ok=True); t0 = time.time(); a = sys.argv[1:]
    if a[0] == "prep":
        import run_hbta
        xyz, names, recs = run_hbta.load("z")
        uds = [r for r in recs if r["state"] == "UDS"]
        sums = [lagged_sums(r["Y"]) for r in uds]
        recs = np.empty(len(uds), dtype=object)
        for i, r in enumerate(uds):
            recs[i] = r["Y"]
        np.savez(RES / "cv_cache_hbta.npz", S=np.array([x for x, _ in sums]), N=np.array([c for _, c in sums]),
                 recs=recs, names=np.array([r["name"] for r in uds]),
                 pats=np.array(hbta_patterns(xyz, names), dtype=object))
        print(f"cache written ({time.time() - t0:.0f}s)", flush=True)
    elif a[0] == "fold":
        dataset, scheme, k = a[1], a[2], int(a[3])
        n, pats, qs, axes, nwin, folds = build(dataset, scheme)
        (RES / "cv_parts").mkdir(exist_ok=True)
        rows = {ax: run_fold(dataset, n, pats, qs, ax, nwin, folds[k], t0) for ax in axes}
        json.dump(dict(qs=list(qs), pats=list(pats), rows=rows), open(RES / "cv_parts" / f"{dataset}_{scheme}_{k}.json", "w"))
    elif a[0] == "combine":
        dataset, scheme = a[1], a[2]
        P = [json.load(open(f)) for f in sorted((RES / "cv_parts").glob(f"{dataset}_{scheme}_*.json"))]
        print(f"{len(P)} fold files", flush=True)
        summarise(dataset, scheme, {ax: [r for p in P for r in p["rows"][ax]] for ax in P[0]["rows"]}, tuple(P[0]["qs"]), P[0]["pats"])
    else:
        dataset, scheme = a[0], (a[1] if len(a) > 1 else "record")
        n, pats, qs, axes, nwin, folds = build(dataset, scheme)
        summarise(dataset, scheme, {ax: [r for f in folds for r in run_fold(dataset, n, pats, qs, ax, nwin, f, t0)] for ax in axes}, qs, pats)


if __name__ == "__main__":
    main()
