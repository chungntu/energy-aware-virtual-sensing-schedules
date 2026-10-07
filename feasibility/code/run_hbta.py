"""Replication of the recoverability experiment on the Hell Bridge Test Arena (HBTA, NTNU).

59 accelerometers at 100 Hz: 18 'AG' on the two truss walls (y,z; AG09 z only) and 40 'AL'
under the deck on a 10-station x 4-line grid (z only).  50 shaker recordings (~620 s):
two shaker positions P1/P2, sweep (SM, Y or Z direction) and noise (NM, Z), undamaged
(UDS, two repetitions) and damage states DS1..DS8.

Main analysis: vertical axis z on all 58 z-capable nodes (3-D coordinates).
Secondary: lateral axis y on the 17 wall nodes that have a y channel.

Splits (all Σ from undamaged records only):
  excitation_split : train P1 UDS (all modes)  -> test P2 UDS   (different shaker position)
  damage_split     : train all UDS             -> test all DS1..DS8
Band 0.5-40 Hz.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recoverability_core import bandpass, build_patterns_generic, count_fig, decision_stats, scatter_fig, score_patterns  # noqa: E402

H5 = Path(r"E:\09 VERY BIG DATA\05_Bridge_Hell_Railway_Truss\DATA\data_100Hz.h5")
OUT = Path(__file__).resolve().parents[1] / "results" / "hbta"
FS = 100.0
RNG = np.random.default_rng(5)


def load(axis: str):
    recs, names, xyz = [], None, None
    with h5py.File(H5, "r") as h:
        for rec in sorted(h.keys()):
            g = h[rec]["acceleration"]
            if names is None:
                names, pos = [], []
                for s in sorted(g.keys()):
                    if axis not in g[s]:
                        continue
                    try:
                        p3 = np.asarray(g[s].attrs["position"], dtype=float).ravel()[:3]
                    except (ValueError, TypeError):
                        continue  # e.g. the shaker force channel 'AS' has a textual position
                    if p3.size == 3:
                        names.append(s); pos.append(p3)
                xyz = np.array(pos)
            if not all(axis in g[s] for s in names):
                print("skip", rec, "missing channel")
                continue
            Y = np.array([np.asarray(g[s][axis]).ravel() for s in names], dtype=float)
            if not (np.all(np.isfinite(Y)) and np.all(Y.std(axis=1) > 1e-12)):
                print("skip", rec, "dead channel")
                continue
            Y = bandpass(Y - Y.mean(axis=1, keepdims=True), FS, 0.5, 40.0)
            tag = rec.split("_")          # MVS, P1/P2, DS/UDS, SM/NM, Y/Z, rep
            recs.append(dict(name=rec, shaker=tag[1], state=tag[2], mode=tag[3], direction=tag[4], Y=Y))
    return xyz, names, recs


def run_axis(axis: str, ks, n_random, k_ref) -> dict:
    xyz, names, recs = load(axis)
    n = len(names)
    print(f"axis {axis}: {len(recs)} records, {n} nodes")
    lines = {}
    if axis == "z":
        deck = [i for i, s in enumerate(names) if s.startswith("AL")]
        xs = np.unique(xyz[deck, 0])
        lines["station_line"] = [[i for i in deck if xyz[i, 0] == x] for x in xs]                       # 10 lines x 4 nodes
        lines["stringer_line"] = [[i for i in deck if abs(xyz[i, 1] - y) < 1e-6] for y in np.unique(xyz[deck, 1])]  # 4 x 10
        lines["side_wall"] = [[i for i, s in enumerate(names) if s.startswith("AG") and xyz[i, 1] > 0],
                              [i for i, s in enumerate(names) if s.startswith("AG") and xyz[i, 1] < 0]]
    else:
        lines["side_wall"] = [[i for i in range(n) if xyz[i, 1] > 0], [i for i in range(n) if xyz[i, 1] < 0]]
    patterns = build_patterns_generic(xyz, ks=ks, n_random=n_random, rng=RNG, lines=lines)
    splits = {
        "excitation_split": ([r for r in recs if r["state"] == "UDS" and r["shaker"] == "P1"], [r for r in recs if r["state"] == "UDS" and r["shaker"] == "P2"]),
        "damage_split": ([r for r in recs if r["state"] == "UDS"], [r for r in recs if r["state"] != "UDS"]),
    }
    out = {"nodes": names, "xyz": xyz.tolist(), "n_patterns": len(patterns), "splits": {}, "decision_stats": {}}
    for sname, (tr, te) in splits.items():
        res = score_patterns(xyz, [r["Y"] for r in tr], [r["Y"] for r in te], patterns, RNG)
        out["splits"][sname] = res
        out["decision_stats"][sname] = {k: decision_stats(res["patterns"], k, k_ref=k_ref) for k in ("cg_pooled", "cg_scaled", "kriging", "oracle", "cg_modal_adaptive")}
        d = out["decision_stats"][sname]["cg_pooled"]
        print(f"  {sname}: n_train={res['n_train']} n_test={res['n_test']} L={res['kriging_length']:.1f} m | rho_r={d['spearman_index_all']:.3f} "
              f"rho_gap={d['spearman_gap_all']:.3f} rho_k={d['spearman_count_all']:.2f} random{k_ref}={d.get('median_random', float('nan')):.3f} "
              f"clustered{k_ref}={d.get('median_clustered', float('nan')):.3f} ratio={d.get('clustered_over_random', float('nan')):.2f}")
        scatter_fig(res["patterns"], ["cg_pooled", "cg_modal_adaptive", "kriging", "oracle"], f"HBTA axis {axis}, {sname}: NMSE vs a priori index",
                    OUT / f"fig_error_vs_index_{axis}_{sname}.png")
        count_fig(res["patterns"], "cg_pooled", f"HBTA axis {axis}, {sname}: arrangement vs count", OUT / f"fig_count_vs_arrangement_{axis}_{sname}.png", RNG)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    out = json.load(open(OUT / "summary.json", encoding="utf-8")) if (OUT / "summary.json").exists() else {}
    wanted = sys.argv[1:] or ["z", "y"]
    for axis, ks, n_random, k_ref in (("z", (6, 12, 18, 24, 30), 60, 18), ("y", (3, 6, 9), 40, 6)):
        if axis not in wanted:
            continue
        try:
            out[axis] = run_axis(axis, ks=ks, n_random=n_random, k_ref=k_ref)
        except Exception as exc:  # noqa: BLE001
            print("axis", axis, "failed:", repr(exc))
        with open(OUT / "summary.json", "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
    print("done ->", OUT)


if __name__ == "__main__":
    main()
