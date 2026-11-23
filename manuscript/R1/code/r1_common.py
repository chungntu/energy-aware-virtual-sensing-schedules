"""R1 shared helpers: data/model loading and a battery-aware variant of the burst-mode design.

greedy_weighted is greedy_period (period_design.py, P = 64, one burst per node) with two additions:
  w[a]   : ranking weight of node a; every move is ranked by gain / (w[a] * energy cost).  w = 1 gives greedy_period.
  cap[a] : maximum energy of node a per period (samples + c * wake-ups); moves that would exceed it are not allowed.
The network budget is still counted in true energy.  With w = 1 and cap = inf the result equals greedy_period.
"""
from __future__ import annotations

import heapq

import numpy as np

from burst_design import MAIN, RES, WIN, Model, joint_cov

BLOCKS = (2, 4, 8)
HARD_PATTERNS = {"nina_real": [0, 1, 3, 4, 14, 15, 18, 19], "one_side_east": [0, 3, 5, 7, 9, 11, 13, 14]}


def load_hardanger(axis):
    """Returns n, J (lagged-covariance joint matrix), test records, positions, node names, patterns (as in the paper)."""
    from fir_index import lagged_cov
    from recoverability_core import build_patterns_generic
    ax = {"y_lateral": 0, "z_vertical": 1}[axis]
    c_ = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c_["Y"], c_["present"], c_["source"]
    with np.errstate(all="ignore"):
        Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True))
    xy = c_["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, ax] for r in tr], WIN // 2), n)
    test = {"storm": [Y[r, :, ax][:, :3584].astype(float) for r in te]}
    pats = dict(HARD_PATTERNS)
    pats["random_0"] = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3))
                        if p["family"] == "random_k8"][0]["lost"]
    return dict(n=n, J=J, test=test, nodes=[str(x) for x in c_["nodes"]], pats=pats, nug=1e-6, train_idx=tr, Y=Y, ax=ax)


def load_hbta():
    z = np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)
    segs = z["segs"].astype(float); info = [str(x) for x in z["info"]]; pats = z["pats"][0]; n = segs.shape[1]
    J = joint_cov(np.load(RES / "hbta_cov_cache.npz")["Cj"], n)
    test = {"NM": [segs[i] for i in range(len(info)) if "_NM_" in info[i]], "SM": [segs[i] for i in range(len(info)) if "_SM_" in info[i]]}
    return dict(n=n, J=J, test=test, info=info, pats={k: list(pats[k]) for k in pats}, nug=3e-4)


def make_model(D, lost):
    O = np.array(lost); A = np.array([i for i in range(D["n"]) if i not in lost])
    model = Model(D["J"], O, D["nug"]); model.O = O
    return model, A


def node_energy(mask, A, c):
    out = {}
    for a in A:
        L = int(mask[a].sum()); out[int(a)] = float(L + (c if 0 < L < mask.shape[1] else 0))
    return out


def greedy_weighted(model, n, A, c, budget, w=None, cap=None):
    from scipy.linalg.blas import dger
    P = WIN; lost = model.lost; jit = model.jit
    Al = [int(a) for a in A]
    w = {a: 1.0 for a in Al} if w is None else {int(a): float(w[a]) for a in Al}
    cap = {a: np.inf for a in Al} if cap is None else {int(a): float(cap[a]) for a in Al}
    S = np.asfortranarray(model.J.copy())
    num = np.einsum("jl,jl->j", S[:, lost], S[:, lost]); dg = np.diag(S).copy()
    chosen = np.zeros((n, P), bool); start = {a: -1 for a in Al}; length = {a: 0 for a in Al}; energy = 0.0
    e_node = {a: 0.0 for a in Al}

    def add(a, t):
        nonlocal S, num, dg
        j = a * WIN + t
        s = S[:, j].copy(); d = s[j] + jit
        S = dger(-1.0 / d, s, s, a=S, overwrite_a=True)
        Sl = S[:, lost]; num = np.einsum("jl,jl->j", Sl, Sl); dg = np.diag(S).copy()
        chosen[a, t] = True

    def take_slot(a, t):
        if length[a] == 0:
            start[a] = t
        elif t == (start[a] - 1) % P:
            start[a] = t
        length[a] += 1
        add(a, t)

    def block_gain(a, t0, b):
        idx = np.array([a * WIN + (t0 + k) % P for k in range(b)])
        Sb = S[np.ix_(idx, idx)] + jit * np.eye(b); Slb = S[np.ix_(lost, idx)]
        return float(np.einsum("ij,ji->", Slb, np.linalg.solve(Sb, Slb.T))), [(t0 + k) % P for k in range(b)]

    heap = []
    for a in Al:
        for b in BLOCKS:
            if b + c > cap[a] + 1e-9:
                continue
            for t0 in range(0, P, 2):
                g, _ = block_gain(a, t0, b)
                heapq.heappush(heap, (-g / ((b + c) * w[a]), a, t0, b))
    while True:
        rem = budget - energy; best = None
        idle = [a for a in Al if length[a] == 0 and 1 + c <= min(rem, cap[a]) + 1e-9]
        if idle:
            loc = (np.array(idle)[:, None] * WIN + np.arange(WIN)[None, :]).ravel()
            wl = np.repeat([w[a] for a in idle], WIN)
            r = num[loc] / (dg[loc] + jit) / ((1.0 + c) * wl); k = int(np.argmax(r))
            a, tt = divmod(int(loc[k]), WIN); best = ("slot", float(r[k]), (a, tt), 1.0 + c)
        for a in Al:
            if 0 < length[a] < P:
                cost = 1.0 - c if length[a] == P - 1 else 1.0
                if cost > rem + 1e-9 or e_node[a] + cost > cap[a] + 1e-9:
                    continue
                for t in {(start[a] - 1) % P, (start[a] + length[a]) % P}:
                    j = a * WIN + t; g = num[j] / (dg[j] + jit)
                    r = g / (cost * w[a]) if cost > 0 else g * 1e12
                    if best is None or r > best[1]:
                        best = ("slot", float(r), (a, t), cost)
        while heap:
            neg, a, t0, b = heap[0]
            if best is not None and -neg <= best[1]:
                break
            heapq.heappop(heap)
            if length[a] > 0 or b + c > min(rem, cap[a]) + 1e-9 or chosen[a, [(t0 + k) % P for k in range(-1, b + 1)]].any():
                continue
            g, times = block_gain(a, t0, b); r = g / ((b + c) * w[a])
            if not heap or r >= -heap[0][0]:
                if best is None or r > best[1]:
                    best = ("block", r, (a, times), b + c)
                break
            heapq.heappush(heap, (-r, a, t0, b))
        if best is None or best[1] <= 0:
            break
        if best[0] == "slot":
            a, t = best[2]; take_slot(a, t)
        else:
            a, times = best[2]
            for t in times:
                take_slot(a, t)
        energy += best[3]; e_node[a] += best[3]
    return chosen
