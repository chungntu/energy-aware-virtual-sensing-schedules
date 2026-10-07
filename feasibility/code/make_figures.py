"""Figures 1-7 of VS4 (PAPER_TOC.md), drawn from feasibility/results.  Output: manuscript/figures/figN_*.{png,pdf}.
Results after the energy-accounting fix of 03/10/2026 (a whole-period node pays no wake-up).
Palette: first five slots of the validated reference categorical order (blue, orange, aqua, yellow, magenta)."""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
OUT = HERE.parents[1] / "manuscript" / "figures"
sys.path.insert(0, str(HERE))
from burst_design import MAIN, Model, WIN, burst_mask, greedy, joint_cov, opt_phases  # noqa: E402

C1, C2, C3, C4, C5 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#dcdbd6", "#ffffff"
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "legend.fontsize": 7.5, "xtick.labelsize": 7.5,
                     "ytick.labelsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2, "lines.markersize": 5,
                     "savefig.dpi": 300, "savefig.bbox": "tight", "font.family": "DejaVu Sans"})
DS = [("hardanger", "storm", "Hardanger (wind, 2 Hz)", C1), ("hbta", "NM", "HBTA, broadband noise (100 Hz)", C2), ("hbta", "SM", "HBTA, sine sweep (100 Hz)", C3)]


JOURNAL_NAMES = {"fig1_problem": "Fig1", "fig2_schedule_families": "Fig2", "fig_hardanger": "Fig3", "fig_hbta": "Fig4",
                 "fig3_reconstruction_prior": "Fig5", "fig4_index_accuracy": "Fig6", "fig5_schedules_c0": "Fig7",
                 "fig6_reconstruction_example": "Fig8", "fig7_wakeup_cost": "Fig9", "fig8_energy_curve": "Fig10"}


SLEEP = "#c9c8c3"


def schedule_raster(ax, mask, height=0.55):
    """Schedule as one thin bar per node on a white background: blue = recording, grey = asleep; rows do not touch."""
    nr, nc = mask.shape
    ax.set_facecolor("white"); ax.grid(False)
    for r in range(nr):
        row = mask[r]
        ax.broken_barh([(-0.5, nc)], (r - height / 2, height), facecolors=SLEEP, edgecolor="none", zorder=1)
        t = 0
        while t < nc:
            if row[t]:
                u = t
                while u < nc and row[u]:
                    u += 1
                ax.broken_barh([(t - 0.5, u - t)], (r - height / 2, height), facecolors=C1, edgecolor="none", zorder=2)
                t = u
            else:
                t += 1
    ax.set_xlim(-0.5, nc - 0.5); ax.set_ylim(nr - 0.5, -0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def schedule_legend(ax, y=1.0, loc="lower right", x=1.0):
    from matplotlib.patches import Patch
    h = [Patch(facecolor=C1, edgecolor="none", label="recording"), Patch(facecolor=SLEEP, edgecolor="none", label="asleep")]
    ax.legend(handles=h, loc=loc, bbox_to_anchor=(x, y), ncol=2, frameon=False, fontsize=7, handlelength=1.2, borderaxespad=0.2)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png")
    try:  # vector copy; matplotlib's PDF backend may fail to load fontTools DLLs from a long venv path on Windows
        fig.savefig(OUT / f"{name}.pdf")
    except ImportError:
        fig.savefig(OUT / f"{name}.svg")
    if name in JOURNAL_NAMES:  # Springer artwork: no titles inside figures, files named FigN, combination art >= 600 dpi
        (OUT / "journal").mkdir(exist_ok=True)
        fig.savefig(OUT / "journal" / f"{JOURNAL_NAMES[name]}.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig); print("saved", name)


# ---------------------------------------------------------------- Hardanger model (Figs 1-2)
def hardanger_model():
    from fir_index import lagged_cov
    c = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = c["Y"], c["present"], c["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    J = joint_cov(lagged_cov([Y[r, :, 1] for r in tr], WIN // 2), n)
    O = np.array([0, 1, 3, 4, 14, 15, 18, 19]); A = np.array([i for i in range(n) if i not in O])
    model = Model(J, O, 1e-6); model.O = O
    return model, n, O, A, c["positions"][:, :2], [str(x) for x in c["nodes"]]


def fig1_fig2():
    model, n, O, A, xy, names = hardanger_model()
    q, m = 0.25, 16
    from period_design import greedy_period
    from wake_cost_design import burst_phase_refine
    rng = np.random.default_rng(11)
    from period_design import runs_of
    c_ex = 2  # realistic for a node waking from deep sleep at 2 Hz (Table 2)
    sched_c8 = burst_phase_refine(model, n, A, greedy_period(model, n, A, c_ex, len(A) * (m + c_ex), WIN), rng)
    # ---- Fig 1 (stacked: sensor layout on top, three periods of the designed schedule below)
    n_per = 3
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 5.9), gridspec_kw={"height_ratios": [1, 1.9], "hspace": 0.75})
    a.grid(False)
    a.scatter(xy[A, 0], xy[A, 1], s=40, color=C1, zorder=3, label="surviving sensor", edgecolor=SURF, linewidth=1)
    a.scatter(xy[O, 0], xy[O, 1], s=40, marker="x", color=INK, zorder=3, label="failed sensor (Storm Nina)", linewidth=1.6)
    for k in range(len(xy)):
        a.annotate(names[k].replace(" East", "E").replace(" Vest", "W"), xy[k], textcoords="offset points",
                   xytext=(0, 7 if xy[k, 1] > 0 else -11), ha="center", fontsize=5.5, color=INK2)
    a.set_xlabel("position along the bridge (m)"); a.set_ylabel("transverse\nposition (m)")
    a.set_title("(a)", loc="left")
    a.set_ylim(xy[:, 1].min() - 7, xy[:, 1].max() + 7)
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.36), ncol=2, frameon=False)
    order = np.argsort(xy[A, 0]); rows = A[order]
    img = np.concatenate([sched_c8[rows]] * n_per, axis=1).astype(float)
    schedule_raster(b, img > 0.5)
    schedule_legend(b, y=-0.19, loc="upper center", x=0.5)
    for k in range(1, n_per):
        b.axvline(k * WIN - 0.5, color=INK2, lw=1, ls="--")
    for k in range(n_per):
        b.text(k * WIN + WIN / 2 - 0.5, -0.9, f"period {k + 1}", ha="center", va="bottom", fontsize=7, color=INK2)
    b.set_yticks(range(len(rows))); b.set_yticklabels([names[i].replace(" Vest", " West") for i in rows], fontsize=6.5)
    b.set_xticks(range(0, n_per * WIN + 1, 32))
    b.set_xlabel("sample")
    act = int(sched_c8[A].any(axis=1).sum()); smp = int(sched_c8[A].sum()); wk = int(sum(runs_of(sched_c8[a_]) for a_ in A if sched_c8[a_].any()))
    b.set_title("(b)", loc="left", pad=14)
    save(fig, "fig1_problem")
    # ---- Fig 2
    masks = {"synchronised": burst_mask(n, {a_: (0, m) for a_ in A}),
             "staggered": burst_mask(n, {a_: (int(rng.integers(WIN)), m) for a_ in A})}
    g, start, length = greedy(model, n, A, len(A) * m, True)
    ph, _ = opt_phases(model, n, A, length, rng, sweeps=1, phases={a_: (start[a_] or 0) for a_ in A})
    masks["designed bursts"] = burst_mask(n, {a_: (ph[a_], length[a_]) for a_ in A})
    masks["free slots"], _, _ = greedy(model, n, A, len(A) * m, False)
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.7), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, (lab, msk) in zip(axs, masks.items()):
        sub = msk[rows]
        schedule_raster(ax, sub)
        wk = int(sum((r & ~np.roll(r, 1)).sum() if not r.all() else 0 for r in msk[A]))
        ax.set_title(f"{lab}\n$\\bar{{\\varepsilon}}$ = {model.rcs(msk):.3f}, {wk} wake-ups", fontsize=7)
        ax.set_xlabel("sample in period")
    axs[0].set_yticks(range(len(rows))); axs[0].set_yticklabels([names[i].replace(" Vest", " West") for i in rows], fontsize=6.5)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(facecolor=C1, edgecolor="none", label="recording"), Patch(facecolor=SLEEP, edgecolor="none", label="asleep")],
               loc="lower center", bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False, fontsize=7, handlelength=1.2)
    save(fig, "fig2_schedule_families")


# ---------------------------------------------------------------- Fig 3: prior
def fig3():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw={"wspace": 0.35})
    meth = [("gauss_joint", "space–time Gaussian"), ("interp_fir_rt", "interp. + re-trained FIR"), ("seq_gauss_fir", "sequential Gaussian"),
            ("somp_fir", "joint-sparse CS + FIR"), ("cs_dct_fir", "per-node CS + FIR")]
    cols = [C1, C2, C3, C4, C5]
    x = np.arange(2); w = 0.16
    for k, ((key, lab), col) in enumerate(zip(meth, cols)):
        vals = []
        for ax_ in ("y_lateral", "z_vertical"):
            r = json.load(open(RES / f"feasibility_{ax_}.json"))
            vals.append(np.median([r[p]["random_q0.25"][key] for p in r]))
        a.bar(x + (k - 2) * w, vals, w * 0.9, color=col, label=lab)
    a.set_yscale("log"); a.set_xticks(x); a.set_xticklabels(["lateral", "vertical"]); a.set_ylabel("NMSE at failed sensors (median)")
    a.axhline(1, color=INK2, lw=0.8, ls=":"); a.text(-0.45, 1.12, "no reconstruction", fontsize=6.5, color=INK2, ha="left")
    a.set_ylim(top=8); a.set_title("(a) Hardanger, random sampling, q = 0.25", loc="left")
    a.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    s = json.load(open(RES / "nmsm_summary.json"))["0.25"]
    pats = ["random_k18", "blob_k18", "side_wall", "deck_row"]
    meth2 = [("gj_3e-4", "space–time Gaussian", C1), ("cs_fir32_nz", "CS fill + noise-aware FIR", "#8a63c7"), ("cs_fir8", "per-node CS + FIR", C5)]
    xb = np.arange(2); wb = 0.22
    for k, (key, lab, col) in enumerate(meth2):
        vals = [np.median([s[exc][p]["median"][key] for p in pats]) for exc in ("NM", "SM")]
        b.bar(xb + (k - 1) * wb, vals, wb * 0.9, color=col, label=lab)
        print("fig3b", lab, [round(v, 4) for v in vals])
    floor = [np.median([s[exc][p]["median"]["full_fir8"] for p in pats]) for exc in ("NM", "SM")]
    for x0, f in zip(xb, floor):
        b.plot([x0 - 1.6 * wb, x0 + 1.6 * wb], [f, f], color=INK, lw=1.4)
    h_, l_ = b.get_legend_handles_labels()
    from matplotlib.lines import Line2D
    h_.append(Line2D([], [], color=INK, lw=1.4)); l_.append("fully recorded survivors")
    print("fig3b floor", [round(v, 4) for v in floor])
    b.set_yscale("log"); b.set_xticks(xb); b.set_xticklabels(["broadband noise", "sine sweep"]); b.set_ylabel("NMSE at failed sensors (median)")
    b.axhline(1, color=INK2, lw=0.8, ls=":"); b.set_ylim(top=8)
    b.set_title("(b) HBTA, damaged records, q = 0.25", loc="left")
    b.legend(h_, l_, frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    save(fig, "fig3_reconstruction_prior")


# ---------------------------------------------------------------- Fig 4: index accuracy
def fig4():
    fig, ax = plt.subplots(figsize=(3.5, 3.2))
    xs, ys = [], []
    for ax_ in ("y_lateral", "z_vertical"):
        r = json.load(open(RES / f"feasibility_{ax_}.json"))
        for p in r:
            for k, v in r[p].items():
                if isinstance(v, dict) and "r_cs" in v:
                    xs.append(v["r_cs"]); ys.append(v["gauss_joint"])
    ax.scatter(xs, ys, s=14, color=C1, alpha=0.85, edgecolor=SURF, linewidth=0.5, label="Hardanger")
    hx, hy = [], []
    for f in glob.glob(str(RES / "burst_parts" / "hbta_*.json")):
        d = json.load(open(f))
        for sname, v in d.items():
            for lab in ("NM", "SM"):
                hx.append(v["r_cs"]); hy.append(v[f"nmse_{lab}"])
    ax.scatter(hx, hy, s=14, color=C2, alpha=0.85, edgecolor=SURF, linewidth=0.5, marker="s", label="HBTA (damaged)")
    lim = [min(min(xs), min(hx)) * 0.7, max(max(ys), max(hy)) * 1.4]
    ax.plot(lim, lim, color=INK2, lw=0.8, ls="--")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("predicted error $\\bar{\\varepsilon}$"); ax.set_ylabel("actual error (NMSE)")
    ax.legend(frameon=False, loc="upper left", fontsize=6.5)
    from scipy.stats import spearmanr
    st = (f"Hardanger: Spearman {spearmanr(xs, ys)[0]:.2f}, realised/$\\bar{{\\varepsilon}}$ {np.median(np.array(ys) / xs):.2f}\n"
          f"HBTA: Spearman {spearmanr(hx, hy)[0]:.2f}, realised/$\\bar{{\\varepsilon}}$ {np.median(np.array(hy) / hx):.1f}")
    print("fig4 stats:", st.replace(chr(10), " | "))
    save(fig, "fig4_index_accuracy")


# ---------------------------------------------------------------- Fig 5: schedules at c = 0
def fig5():
    order = [("burst_sync", "synchronised", C5), ("burst_stag", "staggered", C4), ("burst_opt", "equal bursts,\noptimised phases", C3),
             ("burst_greedy", "designed\nbursts", C1), ("slots_greedy", "free slots\n(reference)", C2)]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True)
    for ax, (ds, lab, title, _) in zip(axs, DS):
        cells = []
        if ds == "hardanger":
            for f in glob.glob(str(RES / "burst_parts" / "hardanger_*.json")):
                cells += list(json.load(open(f)).values())
        else:
            cells = [json.load(open(f)) for f in glob.glob(str(RES / "burst_parts" / "hbta_*.json"))]
        key = f"nmse_{lab}"
        for i, (s, nm, col) in enumerate(order):
            rel = np.median([c[s][key] / c["burst_stag"][key] for c in cells]); wk = np.median([c[s]["wakeups"] for c in cells])
            ax.bar(i, rel, 0.7, color=col)
            print(f"fig5 {title}: {nm.replace(chr(10), ' ')} rel={rel:.2f} wakeups={wk:.0f}")
        ax.set_yscale("log"); ax.set_xticks(range(len(order))); ax.set_xticklabels([o[1] for o in order], fontsize=6, rotation=40, ha="right", rotation_mode="anchor")
        ax.axhline(1, color=INK2, lw=0.8, ls=":"); ax.set_title(title, fontsize=7.5); ax.set_ylim(0.3, 25)
    axs[0].set_ylabel("NMSE relative to staggered (median)")
    save(fig, "fig5_schedules_c0")


# ---------------------------------------------------------------- Fig 6: wake-up cost and mechanism
def fig6():
    rows = json.load(open(RES / "wake_cost_rows.json"))
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
    cs = [0, 2, 8, 32]
    for ds, lab, title, col in DS:
        R = [r for r in rows if r["dataset"] == ds and r["test"] == lab]
        med = [np.median([r["burst_stag"] / r["burst_greedy_c"] for r in R if r["c"] == c]) for c in cs]
        axs[0].plot(range(4), med, marker="o", color=col, label=title.split(" (")[0] if ds == "hardanger" else title.replace(" (100 Hz)", ""))
    # naive consolidation (oracle k) relative to designed
    nv = {}
    wk = {(r["dataset"], r["test"], r["key"], r["c"]): r for r in rows}
    for f in glob.glob(str(RES / "consol_parts" / "*.json")):
        st = Path(f).stem; d = json.load(open(f))
        if st.startswith("hardanger"):
            ax_ = st.replace("hardanger_", "")
            for key, v in d.items():
                p, q, c = key.split("|"); c = int(c[1:])
                r = wk.get(("hardanger", "storm", f"{ax_}|{p}|{q}", c))
                if r:
                    nv.setdefault(("hardanger", "storm", c), []).append(min(x["nmse_storm"] for x in v.values()) / r["burst_greedy_c"])
        else:
            key = st.replace("hbta_", "")
            for c, v in d.items():
                c = int(c[1:])
                for lab in ("NM", "SM"):
                    r = wk.get(("hbta", lab, key, c))
                    if r:
                        nv.setdefault(("hbta", lab, c), []).append(min(x[f"nmse_{lab}"] for x in v.values()) / r[f"burst_greedy_c"])
    for ds, lab, title, col in DS:
        vals = [np.median(nv[(ds, lab, c)]) for c in cs[1:]]
        axs[0].plot(range(1, 4), vals, marker="s", ls="--", lw=1.5, color=col, alpha=0.9)
    axs[0].set_yscale("log"); axs[0].set_xticks(range(4)); axs[0].set_xticklabels([str(c) for c in cs])
    axs[0].set_xlabel("wake-up cost c"); axs[0].set_ylabel("error ratio, rule / design")
    axs[0].axhline(1, color=INK2, lw=0.8, ls=":")
    axs[0].set_title("(a)", loc="left", fontsize=7.5)
    axs[0].set_yticks([1, 1.5, 2, 3, 4, 6, 8, 12, 16]); axs[0].set_yticklabels(["1", "1.5", "2", "3", "4", "6", "8", "12", "16"]); axs[0].minorticks_off()
    law = {}
    for f in glob.glob(str(RES / "law_parts" / "*.json")):
        st = Path(f).stem; ds = "hardanger" if st.startswith("hardanger") else "hbta"
        for p, d in json.load(open(f)).items():
            for key, x in d["designs"].items():
                c = int(key.split("_c")[1]); law.setdefault((ds, c), []).append(x)
    for ds, col, nm in (("hardanger", C1, "Hardanger"), ("hbta", C2, "HBTA")):
        frac = [np.median([x["active"] / len(x["lengths"]) for x in law[(ds, c)]]) for c in cs]
        L = [np.median([x["median_len"] for x in law[(ds, c)]]) for c in cs]
        Lp = [np.median([x["Lstar_pred_active_median"] for x in law[(ds, c)]]) for c in cs]
        axs[1].plot(range(4), frac, marker="o", color=col, label=nm)
        axs[2].plot(range(4), L, marker="o", color=col, label=f"{nm}: designed")
        axs[2].plot(range(4), Lp, marker="o", ls="--", lw=1.5, color=col, mfc=SURF, label=f"{nm}: marginal-value rule")
    for ax in axs[1:]:
        ax.set_xticks(range(4)); ax.set_xticklabels([str(c) for c in cs]); ax.set_xlabel("wake-up cost c")
    axs[1].set_ylabel("survivors awake (fraction)"); axs[1].set_ylim(0, 1.05)
    axs[1].set_title("(b)", loc="left", fontsize=7.5)
    axs[2].set_ylabel("burst length (samples)"); axs[2].set_ylim(0, 70); axs[2].axhline(64, color=INK2, lw=0.8, ls=":")
    axs[2].set_title("(c)", loc="left", fontsize=7.5)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=C1, marker="o", label="Hardanger"),
                        Line2D([], [], color=C2, marker="o", label="HBTA, broadband noise; in (b, c): HBTA"),
                        Line2D([], [], color=C3, marker="o", label="HBTA, sine sweep")],
               loc="lower center", ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig7_wakeup_cost")


# ---------------------------------------------------------------- Fig 7: period
def fig7():
    rows = json.load(open(RES / "period_rows.json"))
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), sharey=True)
    for ax, (ds, lab, title, _) in zip(axs, DS):
        Ps = sorted({r["P"] for r in rows if r["ds"] == ds})
        for c, col in ((0, C1), (8, C2), (32, C3)):
            vals = [np.median([r["cell"]["stag64"][f"nmse_{lab}"] / r["cell"]["greedyP_c"][f"nmse_{lab}"]
                               for r in rows if r["ds"] == ds and r["test"] == lab and r["c"] == c and r["P"] == P]) for P in Ps]
            ax.plot(range(len(Ps)), vals, marker="o", color=col, label=f"c = {c}")
        ax.set_xticks(range(len(Ps))); ax.set_xticklabels([str(P) for P in Ps]); ax.set_xlabel("schedule period P (samples)")
        ax.set_yscale("log"); ax.axhline(1, color=INK2, lw=0.8, ls=":"); ax.set_title(title, fontsize=7.5)
    axs[0].set_ylabel("staggered (P = 64) error / designed error"); axs[1].legend(frameon=False, fontsize=6.5, loc="upper right")
    save(fig, "fig7_period")


# ---------------------------------------------------------------- reconstruction example (time histories)
def fig_reconstruction_example():
    """Measured and reconstructed vertical acceleration at failed sensor H9 East (Storm Ole), staggered vs designed schedule,
    equal energy (q = 0.25, c = 2); same schedules as Figs 1-2."""
    from fir_index import lagged_cov
    from period_design import greedy_period
    from wake_cost_design import burst_phase_refine
    cc = dict(np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
    Y, present, src = cc["Y"], cc["present"], cc["source"]
    Y = np.nan_to_num(Y - np.nanmean(Y, axis=3, keepdims=True)); full = present.all(axis=1); n = Y.shape[1]
    tr = np.flatnonzero(~np.isin(src, ["StormOle", "StormUrd", "StormNina"]) & full)
    te = np.flatnonzero((src == "StormOle") & full)
    J = joint_cov(lagged_cov([Y[r, :, 1] for r in tr], WIN // 2), n)
    O = np.array([0, 1, 3, 4, 14, 15, 18, 19]); A = np.array([i for i in range(n) if i not in O])
    model = Model(J, O, 1e-6); model.O = O
    m, c_ex, target = 16, 2, 14                      # q = 0.25, c = 2, failed sensor H9 East
    rng = np.random.default_rng(11)
    designed = burst_phase_refine(model, n, A, greedy_period(model, n, A, c_ex, len(A) * (m + c_ex), WIN), rng)
    k = int(np.where(O == target)[0][0])
    rec = te[int(np.argmax([np.var(Y[r, target, 1]) for r in te]))]
    y = Y[rec, :, 1].astype(float); nw = y.shape[1] // WIN
    Yw = y[:, :nw * WIN].reshape(n, nw, WIN).transpose(1, 0, 2).reshape(nw, -1)
    true = Yw[:, target * WIN:(target + 1) * WIN].ravel()

    def recon(mask):
        r, obs, K = model.gain(mask)
        pr = (Yw[:, obs] @ K)[:, k * WIN:(k + 1) * WIN].ravel()
        return pr, float(np.sum((true - pr) ** 2) / np.sum(true ** 2))
    # staggered: the median of five random-phase draws (as in Section 5.3)
    draws = [burst_mask(n, {a: (int(ph), m) for a, ph in zip(A, np.random.default_rng(100 + d).integers(0, WIN, len(A)))}) for d in range(5)]
    scored = sorted((recon(msk)[1], d) for d, msk in enumerate(draws))
    staggered = draws[scored[2][1]]
    synchronised = burst_mask(n, {a: (0, m) for a in A})          # all survivors record the same burst
    scheds = [("synchronised", synchronised, C5), ("staggered", staggered, C4), ("designed", designed, C1)]
    preds, nmse = {}, {}
    for lab, mask, _ in scheds:
        preds[lab], nmse[lab] = recon(mask)
    seg = 2 * WIN                                     # 64 s window with the largest response
    s0 = max(range(0, len(true) - seg, WIN), key=lambda s_: np.sum(true[s_:s_ + seg] ** 2))
    t = np.arange(seg) / 2.0
    fig, axs = plt.subplots(3, 1, figsize=(7.2, 5.4), sharex=True, sharey=True, gridspec_kw={"hspace": 0.32})
    for ax, (lab, mask, col), tag in zip(axs, scheds, "abc"):
        idle = ~mask[A].any(axis=0)                   # samples at which no survivor records
        idle_seg = np.tile(idle, seg // WIN)
        for st in np.flatnonzero(idle_seg & ~np.r_[False, idle_seg[:-1]]):
            en = st
            while en < seg and idle_seg[en]:
                en += 1
            ax.axvspan(t[st] - 0.25, t[en - 1] + 0.25, color=SLEEP, alpha=0.45, lw=0, zorder=0)
        ax.plot(t, true[s0:s0 + seg], color=INK, lw=1.4, zorder=2)
        ax.plot(t, preds[lab][s0:s0 + seg], color=col, lw=1.5, ls=(0, (2.2, 1.4)), zorder=3)
        ax.set_title(f"({tag}) {lab} schedule, NMSE {nmse[lab]:.3f}", loc="left")
        ax.set_ylabel("acc. (m/s$^2$)")
    axs[-1].set_xlabel("time (s)")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig.legend(handles=[Line2D([], [], color=INK, lw=1.4, label="measured"), Line2D([], [], color=INK2, lw=1.5, ls=(0, (2.2, 1.4)), label="reconstructed"),
                        Patch(facecolor=SLEEP, alpha=0.45, label="no survivor recording")],
               loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(bottom=0.12)
    print("reconstruction example:", str(src[rec]), nmse, "staggered draws:", [round(x, 4) for x, _ in scored])
    save(fig, "fig6_reconstruction_example")


# ---------------------------------------------------------------- error versus energy budget (c = 2)
def fig_energy_curve():
    rows = json.load(open(RES / "energy_curve_rows.json"))
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=False, gridspec_kw={"wspace": 0.32})
    for ax, (ds, lab, title, _) in zip(axs, DS):
        R = [r for r in rows if r["ds"] == ds and r["test"] == lab]
        ms = sorted({r["m"] for r in R})
        E = [np.median([r["E_frac"] for r in R if r["m"] == m]) for m in ms]
        for key, name, col, ls, mk in (("sync", "synchronised", C5, ":", "^"), ("stag", "staggered", C2, "--", "s"), ("design", "designed", C1, "-", "o")):
            y = [np.median([r[key] for r in R if r["m"] == m]) for m in ms]
            ax.plot(E, y, color=col, ls=ls, marker=mk, ms=4, lw=1.6, label=name)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xticks([0.1, 0.2, 0.5]); ax.set_xticklabels(["0.1", "0.2", "0.5"]); ax.minorticks_off()
        ax.set_title(title, fontsize=7.5); ax.set_xlabel("energy / continuous recording")
    axs[0].set_ylabel("NMSE at failed sensors (median)")
    axs[0].legend(frameon=False, fontsize=6.5, loc="lower left")
    save(fig, "fig8_energy_curve")


# ---------------------------------------------------------------- the two structures (Section 4.1)
def fig_structures():
    """(a) Hardanger Bridge elevation with the 20 accelerometer nodes (positions from the monitoring data set);
    (b-e) HBTA vertical channels, side walls unfolded above and below the deck plan, with the four failure patterns.
    The elevation drawing follows the instrumentation figure of the FT1 project (scripts/draw_bridge_instrumentation_figure.py)."""
    import h5py
    from matplotlib.lines import Line2D
    from matplotlib.patches import Polygon, Rectangle
    sys.path.insert(0, str(MAIN / "code"))
    from recoverability_core import build_patterns_generic

    # ---- Hardanger node positions
    c = np.load(MAIN / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True)
    hn = [str(x) for x in c["nodes"]]; hp = np.asarray(c["positions"], float)

    # ---- HBTA channel positions and failure patterns (exactly as in hbta_joint_test.py)
    h5 = Path(r"E:\09 VERY BIG DATA\05_Bridge_Hell_Railway_Truss\DATA\data_100Hz.h5")
    names, pos = [], []
    with h5py.File(h5, "r") as h:
        g = h[sorted(h.keys())[0]]["acceleration"]
        for s in sorted(g.keys()):
            if "z" not in g[s]:
                continue
            try:
                p3 = np.asarray(g[s].attrs["position"], dtype=float).ravel()[:3]
            except (ValueError, TypeError):
                continue
            if p3.size == 3:
                names.append(s); pos.append(p3)
    xyz = np.array(pos)
    deck = [i for i, s in enumerate(names) if s.startswith("AL")]
    pa = build_patterns_generic(xyz, ks=(18,), n_random=3, rng=np.random.default_rng(5))
    wall = [i for i, s in enumerate(names) if s.startswith("AG") and xyz[i, 1] > 0]
    row = [i for i in deck if abs(xyz[i, 1] - np.unique(xyz[deck, 1])[0]) < 1e-6]
    pats = [("random loss", [p for p in pa if p["family"] == "random_k18"][0]["lost"]),
            ("cluster loss", [p for p in pa if p["family"] == "blob_k18"][0]["lost"]),
            ("loss of one side wall", wall), ("loss of one deck row", row)]

    leg = [Line2D([], [], marker="o", ls="", color=C1, ms=4, label="sensor / surviving channel"),
           Line2D([], [], marker="x", ls="", color=C2, ms=5, mew=1.2, label="failed channel")]
    fig = plt.figure(figsize=(7.2, 3.9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.45, 0.62], hspace=0.40, wspace=0.10)

    # ---- (a) Hardanger elevation
    ax = fig.add_subplot(gs[0, :])
    L, Hn, Hs = 655.0, 201.0, 181.0
    for xt, h in ((-L, Hn), (L, Hs)):
        ax.add_patch(Rectangle((xt - 5, -10), 10, h + 10, fc="#8a8986", ec="none", zorder=2))
        sgn = -1 if xt < 0 else 1
        ax.add_patch(Polygon([(xt + sgn * 5, -10), (xt + sgn * 170, -10), (xt + sgn * 5, 0.55 * h)], closed=True,
                             fc="#ecebe7", ec="none", zorder=0))
    xm = np.linspace(-L, L, 300)
    yc = Hn - 0.74 * Hn * (1 - (xm / L) ** 2); yc = yc - (yc[-1] - Hs) * (xm + L) / (2 * L)
    ax.plot(xm, yc, color=INK2, lw=1.0, zorder=1)
    for xh in np.linspace(-L + 20, L - 20, 44):
        ax.plot([xh, xh], [0, np.interp(xh, xm, yc)], color=GRID, lw=0.5, zorder=0)
    ax.plot([-L - 60, L + 60], [0, 0], color=INK, lw=2.2, zorder=3, solid_capstyle="butt")
    stations = {}
    for n_, p_ in zip(hn, hp):
        stations.setdefault(round(p_[0]), []).append(n_)
    for x, nm in sorted(stations.items()):
        tower = abs(x) >= L - 1
        y = 120.5 if tower else 0.0
        ax.scatter([x], [y], s=26, color=C1, zorder=5, linewidths=0)
        lab = nm[0].split()[0] + (" E/W" if len(nm) > 1 else (" E" if "East" in nm[0] else " W"))
        if tower:
            ax.text(x + (-12 if x > 0 else 12), y, lab, fontsize=6.3, color=INK2, ha="right" if x > 0 else "left", va="center")
        else:
            ax.text(x, y - 16, lab, fontsize=6.3, color=INK2, ha="center", va="top")
    ax.annotate("", xy=(L, -58), xytext=(-L, -58), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.8))
    ax.text(0, -66, "main span 1310 m", fontsize=7, color=INK2, ha="center", va="top")
    ax.text(-L, Hn + 8, "north tower", fontsize=6.5, color=INK2, ha="center", va="bottom")
    ax.text(L, Hs + 8, "south tower", fontsize=6.5, color=INK2, ha="center", va="bottom")
    ax.set_xlim(-L - 120, L + 120); ax.set_ylim(-95, Hn + 30); ax.set_axis_off()
    ax.set_title("(a) Hardanger Bridge", loc="left")

    # ---- (b, c) Hardanger failure patterns other than Storm Nina (Figure 1a), plan view, as in burst_design.py
    hxy = hp[:, :2]
    hpats = [("loss of one deck side", [0, 3, 5, 7, 9, 11, 13, 14]),
             ("random loss", [p for p in build_patterns_generic(hxy, ks=(8,), n_random=10, rng=np.random.default_rng(3))
                              if p["family"] == "random_k8"][0]["lost"])]
    for k, (lab, lost) in enumerate(hpats):
        b = fig.add_subplot(gs[1, k])
        for yy in (6.45, -6.45):
            b.plot([-L, L], [yy, yy], color=GRID, lw=1.0, zorder=1)
        for xt in (-L, L):
            b.plot([xt, xt], [-9, 9], color="#8a8986", lw=2.0, zorder=1)
        ok = np.ones(len(hn), bool); ok[list(lost)] = False
        b.scatter(hxy[ok, 0], hxy[ok, 1], s=11, color=C1, zorder=3, linewidths=0)
        b.scatter(hxy[~ok, 0], hxy[~ok, 1], s=18, marker="x", color=C2, zorder=4, linewidths=1.2)
        b.set_title(f"({'bc'[k]}) {lab} ({len(lost)} sensors)", loc="left", fontsize=7.5)
        b.set_xlim(-L - 60, L + 60); b.set_ylim(-12, 12)
        b.set_xticks([]); b.set_yticks([])
        for sp in b.spines.values():
            sp.set_visible(False)
        if k == 0:
            b.text(-L - 75, 6.45, "east", fontsize=6, color=INK2, ha="right", va="center")
            b.text(-L - 75, -6.45, "west", fontsize=6, color=INK2, ha="right", va="center")
    fig.legend(handles=leg, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02))
    save(fig, "fig_hardanger")

    # ---- HBTA, walls unfolded (separate figure)
    fig = plt.figure(figsize=(7.2, 3.9))
    gs = fig.add_gridspec(2, 2, hspace=0.32, wspace=0.10)
    is_wall = np.array([s.startswith("AG") for s in names])
    zmin = xyz[is_wall, 2].min()
    u = xyz[:, 0]
    v = np.where(is_wall, np.sign(xyz[:, 1]) * (1.6 + 0.45 * (xyz[:, 2] - zmin)), xyz[:, 1])
    def wall_v(z, sgn):
        return sgn * (1.6 + 0.45 * (z - zmin))
    for k, (lab, lost) in enumerate(pats):
        b = fig.add_subplot(gs[k // 2, k % 2])
        for sgn, ztop in ((1, (3.4, 4.1, 4.6, 4.9, 5.0, 4.9, 4.6, 4.1, 3.4)), (-1, (3.4, 4.1, 4.6, 4.9, 5.0, 4.9, 4.6, 4.1, 3.4))):
            xs = np.linspace(-14, 14, 9)
            b.plot(xs, wall_v(np.array(ztop), sgn), color=GRID, lw=1.0, zorder=1)          # top chord
            b.plot([-14, 14], [wall_v(0.6, sgn)] * 2, color=GRID, lw=1.0, zorder=1)         # bottom chord
            for x0 in xs:                                                                    # crossing diagonals
                for x1 in (x0 - 3.5, x0 + 3.5):
                    if -14 <= x1 <= 14:
                        b.plot([x0, x1], [wall_v(0.6, sgn), wall_v(np.interp(x1, xs, ztop), sgn)], color=GRID, lw=0.5, zorder=1)
        for yy in np.unique(np.round(xyz[deck, 1], 3)):
            b.plot([u[deck].min(), u[deck].max()], [yy, yy], color=GRID, lw=0.7, zorder=1)
        ok = np.ones(len(names), bool); ok[list(lost)] = False
        b.scatter(u[ok], v[ok], s=11, color=C1, zorder=3, linewidths=0)
        b.scatter(u[~ok], v[~ok], s=18, marker="x", color=C2, zorder=4, linewidths=1.2)
        b.set_title(f"({'abcd'[k]}) {lab} ({len(lost)} channels)", loc="left", fontsize=7.5)
        b.set_xlim(-17.5, 17); b.set_ylim(-4.0, 4.0)
        b.set_xticks([]); b.set_yticks([])
        for sp in b.spines.values():
            sp.set_visible(False)
        if k % 2 == 0:
            for yv, t in ((3.0, "side wall"), (0.0, "deck"), (-3.0, "side wall")):
                b.text(-15.0, yv, t, fontsize=6, color=INK2, ha="right", va="center")
    fig.legend(handles=leg, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02))
    print("HBTA channels:", len(names), "patterns:", [(l, len(x)) for l, x in pats])
    save(fig, "fig_hbta")


if __name__ == "__main__":
    which = sys.argv[1:] or ["1", "3", "4", "5", "6", "7"]
    if "1" in which or "2" in which:
        fig1_fig2()
    for k, f in (("3", fig3), ("4", fig4), ("5", fig5), ("6", fig6), ("7", fig7), ("rec", fig_reconstruction_example), ("energy", fig_energy_curve), ("structures", fig_structures)):
        if k in which:
            f()
