"""Shared machinery for predicting the reconstruction error of failed sensors (any structure, any geometry).

A dataset is a set of records; each record is an array (n_nodes, n_samples) per axis
plus a presence mask.  The study needs only: node coordinates, a training set of
healthy records to estimate the pooled covariance, and test records to score.

Index:  r(O|A) = tr(S_OO - S_OA S_AA^-1 S_AO) / tr(S_OO), S = pooled training covariance.
Estimators: cg_pooled, cg_scaled, kriging (isotropic exponential on coordinates), oracle.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

SHRINK = 0.05


def shrink_cov(S: np.ndarray, alpha: float = SHRINK) -> np.ndarray:
    return (1 - alpha) * S + alpha * np.diag(np.diag(S))


def cond_gauss(S: np.ndarray, O: np.ndarray, A: np.ndarray) -> np.ndarray:
    return S[np.ix_(O, A)] @ np.linalg.solve(S[np.ix_(A, A)], np.eye(len(A)))


def recoverability_index(S: np.ndarray, O: np.ndarray, A: np.ndarray) -> float:
    Soo = S[np.ix_(O, O)]
    cond = Soo - S[np.ix_(O, A)] @ np.linalg.solve(S[np.ix_(A, A)], S[np.ix_(A, O)])
    return float(np.trace(cond) / np.trace(Soo))


def gap_metric(xy: np.ndarray, O: np.ndarray, A: np.ndarray) -> float:
    return float(np.mean([np.min(np.linalg.norm(xy[A] - xy[o], axis=1)) for o in O]))


# ------------------------------------------------------------------ pattern families
def build_patterns_generic(xy: np.ndarray, ks: tuple[int, ...], n_random: int, rng: np.random.Generator,
                           lines: dict[str, list[list[int]]] | None = None, extra: dict[str, list[int]] | None = None) -> list[dict]:
    """Outage patterns on an arbitrary node geometry.

    random_k{k}   : k nodes uniformly at random
    blob_k{k}     : compact region grown from a seed by nearest-neighbour accretion (every node as seed)
    line families : caller-supplied groups (e.g. all nodes of one station / one girder), combined
                    two at a time when needed to reach ~k
    extra         : named real patterns (e.g. an actual outage)
    """
    n = len(xy)
    pats: list[dict] = []
    if extra:
        for name, lost in extra.items():
            pats.append(dict(family=name, lost=sorted(int(i) for i in lost)))
    for k in ks:
        seen = set()
        tries = 0
        while len([p for p in pats if p["family"] == f"random_k{k}"]) < n_random and tries < 50 * n_random:
            tries += 1
            lost = tuple(sorted(int(i) for i in rng.choice(n, k, replace=False)))
            if lost in seen:
                continue
            seen.add(lost)
            pats.append(dict(family=f"random_k{k}", lost=list(lost)))
        seen_b = set()
        for seed in range(n):
            order = np.argsort(np.linalg.norm(xy - xy[seed], axis=1), kind="stable")
            lost = tuple(sorted(int(i) for i in order[:k]))
            if lost not in seen_b:
                seen_b.add(lost)
                pats.append(dict(family=f"blob_k{k}", lost=list(lost)))
    if lines:
        for fam, groups in lines.items():
            for g in groups:
                pats.append(dict(family=fam, lost=sorted(int(i) for i in g)))
            for g1, g2 in itertools.combinations(groups, 2):
                pats.append(dict(family=fam + "_x2", lost=sorted(set(int(i) for i in g1) | set(int(i) for i in g2))))
    pats = [p for p in pats if 1 <= len(p["lost"]) <= n - 3]   # keep at least three active nodes
    for p in pats:
        p["k"] = len(p["lost"])
    return pats



def modal_adaptive_cov(Phi: np.ndarray, yA: np.ndarray, A: np.ndarray, n: int) -> np.ndarray:
    """Record-adaptive covariance with a FIXED spatial basis Phi (n x m, from healthy data).

    The modal energies lambda_j >= 0 and a white nugget s2 are re-estimated from the active
    nodes only:  S_AA(record) ~ Phi_A diag(lambda) Phi_A^T + s2 I   (non-negative least squares
    on the upper triangle), then S = Phi diag(lambda) Phi^T + s2 I on all n nodes.
    """
    from scipy.optimize import nnls
    m = Phi.shape[1]
    S_AA = yA @ yA.T / yA.shape[1]
    PA = Phi[A]
    iu = np.triu_indices(len(A))
    cols = [np.outer(PA[:, j], PA[:, j])[iu] for j in range(m)]
    cols.append(np.eye(len(A))[iu])
    M = np.stack(cols, axis=1)
    w = np.sqrt(np.where(iu[0] == iu[1], 1.0, 2.0))
    coef, _ = nnls(M * w[:, None], S_AA[iu] * w)
    lam, s2 = coef[:m], max(coef[m], 1e-12 * np.trace(S_AA) / len(A))
    return (Phi * lam) @ Phi.T + s2 * np.eye(n)


def choose_n_modes(S: np.ndarray, Y_train, patterns, rng, grid=(4, 6, 8, 12, 16, 24), n_rec=12, n_pat=15):
    """Pick the basis size m for the adaptive estimator on training records (random patterns)."""
    n = S.shape[0]
    evals, evecs = np.linalg.eigh(S)
    order = np.argsort(evals)[::-1]
    rand = [p for p in patterns if p["family"].startswith("random")][:n_pat]
    rows = rng.choice(len(Y_train), min(n_rec, len(Y_train)), replace=False)
    best_m, best_e = grid[0], np.inf
    for m in grid:
        if m >= n - 3:
            continue
        Phi = evecs[:, order[:m]]
        errs = []
        for p in rand:
            O = np.array(p["lost"]); A = np.array([i for i in range(n) if i not in p["lost"]])
            if len(A) <= m:
                continue
            for r in rows:
                Sr = modal_adaptive_cov(Phi, Y_train[r][A], A, n)
                errs.append(np.sum((Y_train[r][O] - cond_gauss(Sr, O, A) @ Y_train[r][A]) ** 2) / np.sum(Y_train[r][O] ** 2))
        if errs and np.nanmean(errs) < best_e:
            best_e, best_m = np.nanmean(errs), m
    return best_m, evecs[:, order[:best_m]]


# ------------------------------------------------------------------------ scoring
def fit_kriging_length(xy, Y_train, patterns, rng, grid, n_rec=20, n_pat=20):
    """Pick the exponential length scale minimising NMSE on training records for random patterns."""
    n = len(xy)
    D = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)
    best_L, best_e = grid[0], np.inf
    rand = [p for p in patterns if p["family"].startswith("random")][:n_pat]
    rows = rng.choice(len(Y_train), min(n_rec, len(Y_train)), replace=False)
    for L in grid:
        K = np.exp(-D / L) + 1e-3 * np.eye(n)
        errs = []
        for p in rand:
            O = np.array(p["lost"]); A = np.array([i for i in range(n) if i not in p["lost"]])
            W = cond_gauss(K, O, A)
            for r in rows:
                errs.append(np.sum((Y_train[r][O] - W @ Y_train[r][A]) ** 2) / np.sum(Y_train[r][O] ** 2))
        if np.nanmean(errs) < best_e:
            best_e, best_L = np.nanmean(errs), L
    return best_L


def score_patterns(xy, Y_train, Y_test, patterns, rng, krig_grid=(0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512)):
    """Y_*: list of arrays (n_nodes, n_samples), zero-mean per channel, all nodes present."""
    n = len(xy)
    T = Y_train[0].shape[1]
    S = shrink_cov(np.mean([Yr @ Yr.T / Yr.shape[1] for Yr in Y_train], axis=0))
    sd_tr = np.sqrt(np.diag(S))
    R = S / np.outer(sd_tr, sd_tr)
    L = fit_kriging_length(xy, Y_train, patterns, rng, krig_grid)
    D = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)
    K = np.exp(-D / L) + 1e-3 * np.eye(n)
    S_test = [shrink_cov(Yr @ Yr.T / Yr.shape[1]) for Yr in Y_test]
    n_modes, Phi = choose_n_modes(S, Y_train, patterns, rng)
    rows = []
    for p in patterns:
        O = np.array(p["lost"]); A = np.array([i for i in range(n) if i not in p["lost"]])
        W_pool, W_corr, W_krig = cond_gauss(S, O, A), cond_gauss(R, O, A), cond_gauss(K, O, A)
        e = {k: [] for k in ("cg_pooled", "cg_scaled", "kriging", "oracle", "cg_modal_adaptive")}
        for Yr, Sr in zip(Y_test, S_test):
            yA, yO = Yr[A], Yr[O]
            denom = np.sum(yO ** 2)
            e["cg_pooled"].append(np.sum((yO - W_pool @ yA) ** 2) / denom)
            if len(A) > n_modes:
                S_ad = modal_adaptive_cov(Phi, yA, A, n)
                e["cg_modal_adaptive"].append(np.sum((yO - cond_gauss(S_ad, O, A) @ yA) ** 2) / denom)
            else:
                e["cg_modal_adaptive"].append(np.nan)
            sA = yA.std(axis=1) + 1e-12
            logsO = np.array([np.mean(np.log(sA) + np.log(sd_tr[o]) - np.log(sd_tr[A])) for o in O])
            pred = np.exp(logsO)[:, None] * (W_corr @ (yA / sA[:, None]))
            e["cg_scaled"].append(np.sum((yO - pred) ** 2) / denom)
            e["kriging"].append(np.sum((yO - W_krig @ yA) ** 2) / denom)
            e["oracle"].append(np.sum((yO - cond_gauss(Sr, O, A) @ yA) ** 2) / denom)
        rows.append(dict(family=p["family"], k=p["k"], lost=p["lost"], r_index=recoverability_index(S, O, A),
                         r_index_corr=recoverability_index(R, O, A), gap_m=gap_metric(xy, O, A),
                         **{k: float(np.nanmedian(v)) for k, v in e.items()},
                         **{k + "_mean": float(np.nanmean(v)) for k, v in e.items()}))
    single_r = [recoverability_index(S, np.array([i]), np.array([a for a in range(n) if a != i])) for i in range(n)]
    return dict(kriging_length=float(L), n_modes_adaptive=int(n_modes), patterns=rows, single_node_index_r=single_r, n_train=len(Y_train), n_test=len(Y_test))


def decision_stats(rows: list[dict], err_key: str, k_ref: int, idx_key: str = "r_index") -> dict:
    rows = [r for r in rows if np.isfinite(r[err_key])]
    kk = [r for r in rows if abs(r["k"] - k_ref) <= 1]
    rand = [r[err_key] for r in kk if r["family"].startswith("random")]
    clus = [r[err_key] for r in kk if not r["family"].startswith("random")]
    out = dict(spearman_index_all=float(spearmanr([r[idx_key] for r in rows], [r[err_key] for r in rows]).statistic),
               spearman_gap_all=float(spearmanr([r["gap_m"] for r in rows], [r[err_key] for r in rows]).statistic),
               spearman_count_all=float(spearmanr([r["k"] for r in rows], [r[err_key] for r in rows]).statistic),
               k_ref=k_ref, n_random_kref=len(rand), n_clustered_kref=len(clus))
    if rand and clus:
        out.update(median_random=float(np.median(rand)), median_clustered=float(np.median(clus)),
                   clustered_over_random=float(np.median(clus) / max(np.median(rand), 1e-12)),
                   spearman_index_kref=float(spearmanr([r[idx_key] for r in kk], [r[err_key] for r in kk]).statistic))
    return out


def scatter_fig(rows, err_keys, title, path):
    fams = sorted({r["family"] for r in rows})
    fig, axes = plt.subplots(1, len(err_keys), figsize=(5.0 * len(err_keys), 4.4), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, key in zip(axes, err_keys):
        for fam in fams:
            sel = [r for r in rows if r["family"] == fam]
            mk = "o" if fam.startswith("random") else ("*" if "real" in fam else "s")
            ax.scatter([r["r_index"] for r in sel], [r[key] for r in sel], s=90 if "real" in fam else 16, marker=mk, alpha=0.7, label=fam)
        ax.set_xlabel("a priori index r = tr(Σ_O|A)/tr(Σ_OO)")
        ax.set_title(key)
        ax.set_yscale("log")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("NMSE (median over test records)")
    axes[-1].legend(fontsize=5, loc="lower right", ncol=2)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def count_fig(rows, err_key, title, path, rng):
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    for prefix, lab, c in (("random", "random", "C0"), ("blob", "compact blob", "C3"), ("station", "whole station line(s)", "C1"),
                           ("stringer", "whole stringer line(s)", "C2"), ("side", "one side", "C4"), ("real", "real outage", "k")):
        sel = [r for r in rows if r["family"].startswith(prefix) or (prefix == "real" and "real" in r["family"])]
        if sel:
            ax.scatter([r["k"] + rng.normal(0, 0.12) for r in sel], [r[err_key] for r in sel], s=16 if prefix != "real" else 140,
                       marker="o" if prefix != "real" else "*", alpha=0.65, color=c, label=lab, zorder=5 if prefix == "real" else 2)
    ax.set_yscale("log")
    ax.set_xlabel("number of lost nodes k")
    ax.set_ylabel(err_key + " NMSE")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def bandpass(Y: np.ndarray, fs: float, lo: float, hi: float) -> np.ndarray:
    from scipy.signal import butter, sosfiltfilt
    sos = butter(4, (lo, hi), btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, Y, axis=-1)
