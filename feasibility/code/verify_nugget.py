"""Re-score the joint Gaussian on the TEST data with the nuggets chosen by cv_nugget.py (group CV, healthy data only).

Nugget rules (see cv_nugget.py): fixed nu (relative to the mean prior variance s), or SNR-aware nu_t = nu0 * s / e_w with
e_w the mean square of the observed samples of the window.
  hardanger <fix_y> <fix_z> <snr_y> <snr_z> : 13 storm records, 5 outage patterns x (random, burst_stag, burst_sync) x
        q (0.5, 0.25, 0.1); old nugget 1e-6 (test 1), fixed CV and SNR-aware CV scored on identical masks (one eigh per
        window); non-overlapping windows scored on [16, T-16) like test 1; fair-baseline medians from feasibility_{axis}.json.
  hbta <q> <rule:value> [<rule:value> ...]   : exact masks of hbta_joint_test.py (rng = default_rng(int(q*1000)), same
        segment order), sliding windows (64, hop 32); a rule written as fixed:0.01:2 is scored on the first 2 segments only
        (sanity check against the stored nugget-1e-2 run); CS-DCT + FIR read from hbta_joint_q{q}_nug0.01.json (same masks).
"""
from __future__ import annotations

import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
MAIN = Path(r"E:\03 RESEARCH PAPERS\02 WRITING\VS3_hardanger_recoverability_limit_compressive_virtual_sensing")
sys.path.insert(0, str(MAIN / "code"))
from recoverability_core import build_patterns_generic  # noqa: E402

WIN, LFIR = 64, 16


def seed(*parts) -> int:
    return zlib.crc32("|".join(map(str, parts)).encode())


def hardanger(fix_y, fix_z, snr_y, snr_z) -> None:
    from feasibility_test import NINA, ONESIDE, QS, SCHEMES, joint_cov, make_mask
    from fir_index import lagged_cov
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); xy = c["positions"][:, :2]; full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full); te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
    te = te[np.linspace(0, len(te) - 1, 13).astype(int)]
    pats = {"nina_real": NINA, "one_side_east": ONESIDE}
    rnd = [p for p in build_patterns_generic(xy, ks=(8,), n_random=10, rng=np.random.default_rng(3)) if p["family"] == "random_k8"]
    for i in range(3):
        pats[f"random_{i}"] = rnd[i]["lost"]
    out = {}
    fair = ("gauss_spatial", "seq_gauss_fir", "interp_fir", "interp_fir_rt", "cs_dct_fir", "somp_fir")
    for ax_i, ax, nf, ns in ((0, "y_lateral", fix_y, snr_y), (1, "z_vertical", fix_z, snr_z)):
        train = [Y[r, :, ax_i] for r in tr]; test = [Y[r, :, ax_i][:, :3584].astype(float) for r in te]; T = 3584
        Cj = lagged_cov(train, WIN // 2); J = joint_cov(Cj, WIN // 2, n, WIN); s = np.trace(J) / J.shape[0]
        old = json.load(open(RES / f"feasibility_{ax}.json"))
        res = {}
        for pname, lost in pats.items():
            O = np.array(lost); A = np.array([i for i in range(n) if i not in lost])
            lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
            for scheme in SCHEMES:
                for q in QS:
                    rng = np.random.default_rng(seed("verify", ax, pname, scheme, q))
                    e = {"old_1e-6": [], "fixed_cv": [], "snr_cv": []}
                    for Yt in test:
                        keep = make_mask(n, T, A, q, scheme, rng)
                        pred = {k: np.zeros((len(O), T)) for k in e}
                        for w in range(0, T, WIN):
                            obs = np.flatnonzero(keep[:, w:w + WIN].reshape(-1))
                            yo = Yt[:, w:w + WIN].reshape(-1)[obs]
                            lam, U = np.linalg.eigh(J[np.ix_(obs, obs)])
                            b = U.T @ yo; G = J[np.ix_(lost_idx, obs)] @ U
                            e_w = max(float(np.mean(yo ** 2)), 1e-12 * s)
                            for k, add in (("old_1e-6", 1e-6 * s), ("fixed_cv", nf * s), ("snr_cv", ns * s * s / e_w)):
                                pred[k][:, w:w + WIN] = (G @ (b / (lam + add))).reshape(len(O), WIN)
                        tru = Yt[O][:, LFIR:T - LFIR]
                        for k in e:
                            e[k].append(float(np.sum((tru - pred[k][:, LFIR:T - LFIR]) ** 2) / np.sum(tru ** 2)))
                    o = old[pname][f"{scheme}_q{q}"]
                    res[f"{pname}|{scheme}|{q}"] = {k: float(np.median(v)) for k, v in e.items()} | {"best_fair_test1": min(o[m] for m in fair)}
            print(f"[{ax}] {pname} done", flush=True)
        v = {k: np.array([r[k] for r in res.values()]) for k in ("old_1e-6", "fixed_cv", "snr_cv", "best_fair_test1")}
        summ = dict(fixed_nugget=nf, snr_nu0=ns, n_cells=len(v["old_1e-6"]))
        for k in ("fixed_cv", "snr_cv"):
            r = v[k] / v["old_1e-6"]
            summ[f"{k}_over_old_median"] = float(np.median(r)); summ[f"{k}_over_old_range"] = [float(r.min()), float(r.max())]
            summ[f"{k}_wins_vs_best_fair"] = int(np.sum(v[k] < v["best_fair_test1"]))
            summ[f"best_fair_over_{k}_median"] = float(np.median(v["best_fair_test1"] / v[k]))
        summ["best_fair_over_old_median"] = float(np.median(v["best_fair_test1"] / v["old_1e-6"]))
        out[ax] = dict(summary=summ, cells=res)
        print(f"== hardanger {ax}: {json.dumps(summ)}", flush=True)
        json.dump(out, open(RES / "verify_nugget_hardanger.json", "w"), indent=1)


def gj_sliding(Yt, keep, A, J, n, O, rule, val):
    """Sliding-window (64, hop 32, centre kept) conditional mean of the lost nodes, fixed or SNR-aware nugget."""
    T = Yt.shape[1]; pred = np.zeros((len(O), T)); wsum = np.zeros(T)
    s = np.trace(J) / J.shape[0]; lo, hi = (WIN - 32) // 2, (WIN + 32) // 2
    lost_idx = np.concatenate([np.arange(o * WIN, (o + 1) * WIN) for o in O])
    starts = list(range(0, T - WIN + 1, 32))
    for k, w in enumerate(starts):
        m = np.zeros((n, WIN), bool); m[A] = keep[A, w:w + WIN]
        obs = np.flatnonzero(m.reshape(-1)); yo = Yt[:, w:w + WIN].reshape(-1)[obs]
        add = val * s if rule == "fixed" else val * s * s / max(float(np.mean(yo ** 2)), 1e-12 * s)
        alpha = cho_solve(cho_factor(J[np.ix_(obs, obs)] + add * np.eye(len(obs))), yo)
        p = (J[np.ix_(lost_idx, obs)] @ alpha).reshape(len(O), WIN)
        a0 = 0 if k == 0 else lo; a1 = WIN if k == len(starts) - 1 else hi
        pred[:, w + a0:w + a1] += p[:, a0:a1]; wsum[w + a0:w + a1] += 1
    return pred / np.maximum(wsum, 1)


def hbta(q: float, specs: list[str]) -> None:
    import run_hbta
    from hbta_joint_test import CHUNK, N_TEST, joint_cov, nmse
    LF = 8
    xyz, names, recs = run_hbta.load("z"); n = len(names)
    test_recs = [r for r in recs if r["state"] != "UDS"][:N_TEST]
    segs = []
    for r in test_recs:
        T0 = r["Y"].shape[1]
        for s0 in (0, (T0 - CHUNK) // 2, T0 - CHUNK):
            segs.append((r["name"], s0, r["Y"][:, s0:s0 + CHUNK]))
    del recs
    z = np.load(RES / "hbta_cov_cache.npz"); J = joint_cov(z["Cj"], 32, n, 64)
    from cv_nugget import hbta_patterns
    pats = hbta_patterns(xyz, names)
    stored = json.load(open(RES / f"hbta_joint_q{q}_nug0.01.json"))
    e = np.array(stored["energy_ratio"]); ok = e >= 0.05
    only_energetic = bool(specs) and specs[0] == "energetic"
    specs = [sp for sp in specs if sp != "energetic"]
    rules = []
    for sp in specs:
        t = sp.split(":"); rules.append((f"{t[0]}_{t[1]}", t[0], float(t[1]), int(t[2]) if len(t) > 2 else len(segs)))
    rng = np.random.default_rng(int(q * 1000)); t0 = time.time()
    res = {p: {lab: [] for lab, *_ in rules} for p in pats}
    for si, (rname, s0, Yt) in enumerate(segs):
        T = Yt.shape[1]; keep = rng.random((n, T)) < q
        for pname, lost in pats.items():
            O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); truth = Yt[O][:, LF:T - LF]
            for lab, rule, val, nseg in rules:
                if si < nseg and only_energetic and not ok[si]:
                    res[pname][lab].append(float("nan"))
                elif si < nseg:
                    res[pname][lab].append(nmse(truth, gj_sliding(Yt, keep, A, J, n, O, rule, val)[:, LF:T - LF]))
        print(f"[q={q} {time.time() - t0:5.0f}s] seg {si + 1}/{len(segs)} {rname} @{s0}: " + " | ".join(
            f"{p}: cs={stored['raw'][p]['cs_dct_fir'][si]:.3f} stored_gj1e-2={stored['raw'][p]['gauss_joint'][si]:.3f} "
            + " ".join(f"{lab}={res[p][lab][-1]:.3f}" for lab, *_r in rules if len(res[p][lab]) == si + 1) for p in pats), flush=True)
        json.dump(dict(q=q, rules=specs, raw=res), open(RES / f"verify_nugget_hbta_q{q}_{'_'.join(s.replace(':', '') for s in specs)}.json", "w"), indent=1)
    summ = {}
    for p in pats:
        cs = np.array(stored["raw"][p]["cs_dct_fir"]); g2 = np.array(stored["raw"][p]["gauss_joint"])
        d = dict(energetic_median_cs=float(np.median(cs[ok])), energetic_median_gj_1e2_stored=float(np.median(g2[ok])))
        for lab, rule, val, nseg in rules:
            g = np.array(res[p][lab])
            if len(g) == len(segs):
                d[f"energetic_median_{lab}"] = float(np.median(g[ok])); d[f"{lab}_better_than_cs"] = f"{int(np.sum(g[ok] < cs[ok]))}/{int(ok.sum())}"
                d[f"median_cs_over_{lab}"] = float(np.median(cs[ok] / g[ok])); d[f"median_{lab}_over_gj1e-2"] = float(np.median(g[ok] / g2[ok]))
            else:
                d[f"sanity_max_abs_diff_{lab}_vs_stored"] = float(np.nanmax(np.abs(g - g2[:len(g)])))
        summ[p] = d
        print(f"== {p}: {json.dumps(d)}", flush=True)
    json.dump(dict(q=q, rules=specs, summary=summ, raw=res), open(RES / f"verify_nugget_hbta_q{q}_{'_'.join(s.replace(':', '') for s in specs)}.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "hardanger":
        hardanger(*map(float, sys.argv[2:6]))
    else:
        hbta(float(sys.argv[2]), sys.argv[3:])
