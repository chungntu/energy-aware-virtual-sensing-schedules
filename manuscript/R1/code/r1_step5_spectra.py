"""R1 step 5 (R2.1): measured and reconstructed spectra of a failed channel, healthy and damaged HBTA, same excitation.

Covariances are re-learned from the undamaged records WITHOUT the two P2 records of 27-09-2020 (MVS_P2_UDS_NM_Z_01,
MVS_P2_UDS_SM_Z_01), which serve as healthy test records under the same shaker position and excitation as the damaged
P2 records (DS1-DS5 were recorded 27-09 and 28-09).
  screen : for every channel that fails in one of the four patterns, Welch PSD (nperseg 4096, 0.024 Hz) of the healthy
           test record and of each damaged record (NM); the main peaks are matched and their frequency and amplitude
           changes listed.
  run    : full-length reconstruction of the healthy and damaged records (NM and SM) with the c-aware design and the
           staggered schedule (q = 0.25, c = 2, P = 64) and with continuous recording of all survivors (reference);
           PSDs of the measured and reconstructed failed channel, peak frequencies and amplitudes.
Usage: python r1_step5_spectra.py screen | run <pattern> <channel> <DS> <f0>
  f0: centre of the band (f0 +- 0.5 Hz) in which the damage changes the measured spectrum; the change of the band-mean
      log10 PSD from healthy to damaged is compared between measured and reconstructed signals.
Output: R1/results/r1/step5_*.json, R1/figures/fig_spectra-r1.png
"""
from __future__ import annotations

import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks, welch

import run_hbta
from burst_design import WIN, Model, burst_mask, joint_cov
from fir_index import lagged_cov
from period_design import greedy_period
from r1_paths import FIG, RES

OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)
HOLD = ("MVS_P2_UDS_NM_Z_01", "MVS_P2_UDS_SM_Z_01")
FS = 100.0; NPS = 4096


def setup():
    xyz, names, recs = run_hbta.load("z"); n = len(names)
    train = [r["Y"] for r in recs if r["state"] == "UDS" and r["name"] not in HOLD]
    J = joint_cov(lagged_cov(train, WIN // 2), n)
    pats = dict(np.load(RES / "hbta_nmsm_segments.npz", allow_pickle=True)["pats"][0])
    byname = {r["name"]: r["Y"] for r in recs}
    return n, names, J, pats, byname, len(train)


def psd(x):
    f, p = welch(x, fs=FS, nperseg=NPS)
    return f, p


def peaks(f, p, fmin=0.5, fmax=40.0, k=6):
    sel = (f >= fmin) & (f <= fmax)
    idx, _ = find_peaks(p * sel, prominence=0.05 * p[sel].max())
    top = sorted(idx, key=lambda i: -p[i])[:k]
    return sorted((float(f[i]), float(p[i])) for i in top)


def match(pa, pb, tol=1.0):
    out = []
    for fa, aa in pa:
        cand = [(abs(fb - fa), fb, ab) for fb, ab in pb if abs(fb - fa) <= tol]
        if cand:
            _, fb, ab = min(cand); out.append(dict(f_h=fa, f_d=fb, df=fb - fa, amp_ratio=ab / aa))
    return out


def screen():
    n, names, J, pats, Y, ntr = setup()
    failed = sorted({int(c) for p in pats.values() for c in p})
    res = {}
    fH = {ch: psd(Y[HOLD[0]][ch]) for ch in failed}
    for ds in [f"DS{i}" for i in range(1, 9)]:
        Yd = Y[f"MVS_P2_{ds}_NM_Z_01"]
        for ch in failed:
            f, pd = psd(Yd[ch]); m = match(peaks(*fH[ch]), peaks(f, pd))
            score = max([abs(x["df"]) for x in m] + [0.0]); amp = max([abs(np.log(x["amp_ratio"])) for x in m] + [0.0])
            res[f"{ds}|{ch}"] = dict(channel=names[ch], max_abs_df=score, max_log_amp=amp, matches=m,
                                     patterns=[p for p, l in pats.items() if ch in l])
    json.dump(res, open(OUT / "step5_screen.json", "w"), indent=1)
    top = sorted(res.items(), key=lambda kv: -kv[1]["max_abs_df"])[:15]
    for k, v in top:
        print(k, v["channel"], v["patterns"], f"max|df|={v['max_abs_df']:.3f} Hz  max|log amp|={v['max_log_amp']:.2f}",
              [(round(x['f_h'], 2), round(x['df'], 3), round(x['amp_ratio'], 2)) for x in v["matches"]])
    print("training records:", ntr)


def reconstruct(model, M, Y):
    """Full-length reconstruction of the lost channels with the periodic mask M (window = period = 64)."""
    r, obs, K = model.gain(M); n = Y.shape[0]; nw = Y.shape[1] // WIN
    Yw = Y[:, :nw * WIN].reshape(n, nw, WIN).transpose(1, 0, 2).reshape(nw, -1)
    P = Yw[:, obs] @ K
    out = {}
    for i, o in enumerate(model.O):
        out[int(o)] = P[:, i * WIN:(i + 1) * WIN].reshape(-1)
    return out, float(r)


HEALTHY, DAMAGED = "#0072B2", "#D55E00"                    # blue / vermillion (colour-blind safe)


def plot(f0=None, half=2.5):
    """Figure 7 from the saved curves: one panel per excitation, f0 +- half Hz; healthy blue, damaged vermillion;
    measured solid, reconstructed with the designed schedule dashed."""
    z = np.load(OUT / "step5_curves.npz"); f0 = float(z["f0"]) if f0 is None else f0
    lo, hi = max(0.5, f0 - half), f0 + half
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, mode, title in zip(axs, ("NM", "SM"), ("(a) Broadband noise", "(b) Sine sweep")):
        for (lab, kind), sty in {("healthy", "measured"): dict(c=HEALTHY, lw=1.8, ls="-"),
                                 ("healthy", "design"): dict(c=HEALTHY, lw=1.3, ls="--"),
                                 ("damaged", "measured"): dict(c=DAMAGED, lw=1.8, ls="-"),
                                 ("damaged", "design"): dict(c=DAMAGED, lw=1.3, ls="--")}.items():
            f, p = z["|".join((mode, lab, kind))]; sel = (f >= lo) & (f <= hi)
            ax.semilogy(f[sel], p[sel], label=f"{lab}, {'measured' if kind == 'measured' else 'reconstructed'}", **sty)
        ax.axvspan(f0 - 0.5, f0 + 0.5, color="0.9", zorder=0)
        ax.set_xlim(lo, hi); ax.set_xlabel("Frequency (Hz)"); ax.set_title(title, fontsize=10)
    axs[0].set_ylabel(r"PSD ((m/s$^2$)$^2$/Hz)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(FIG / "fig_spectra-r1.png", dpi=200)
    (FIG / "journal").mkdir(exist_ok=True)  # artwork file for the journal: Figure 7 of the revised manuscript
    fig.savefig(FIG / "journal" / "Fig7_spectra-r1.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})


def band_level(f, p, f0, hw=0.5):
    sel = (f >= f0 - hw) & (f <= f0 + hw)
    return float(np.mean(np.log10(p[sel])))


def run(pname, ch, ds, f0):
    f0 = float(f0)
    n, names, J, pats, Y, ntr = setup(); lost = list(pats[pname]); ch = int(ch); assert ch in lost
    O = np.array(lost); A = np.array([i for i in range(n) if i not in lost]); model = Model(J, O, 3e-4); model.O = O
    q, c = 0.25, 2; m = int(round(q * WIN))
    rng = np.random.default_rng(11)
    sched = {"design": greedy_period(model, n, A, c, len(A) * (m + c), WIN),
             "staggered": burst_mask(n, {a: (int(rng.integers(WIN)), m) for a in A})}
    full = np.zeros((n, WIN), bool); full[A] = True; sched["continuous"] = full
    res = dict(pattern=pname, channel=names[ch], damage_state=ds, q=q, c=c, training_records=ntr, cases={})
    curves = {}
    for mode in ("NM", "SM"):
        for lab, rec in (("healthy", f"MVS_P2_UDS_{mode}_Z_01"), ("damaged", f"MVS_P2_{ds}_{mode}_Z_01")):
            X = Y[rec]; nw = X.shape[1] // WIN; truth = X[ch, :nw * WIN]
            f, pm = psd(truth); curves[(mode, lab, "measured")] = (f, pm)
            entry = dict(record=rec, measured_peaks=peaks(f, pm), measured_band=band_level(f, pm, f0))
            for sname in ("design", "staggered", "continuous"):
                rec_sig, rcs = reconstruct(model, sched[sname], X)
                xr = rec_sig[ch]; fr, pr = psd(xr); curves[(mode, lab, sname)] = (fr, pr)
                entry[sname] = dict(rcs=rcs, nmse=float(np.sum((xr - truth) ** 2) / np.sum(truth ** 2)), peaks=peaks(fr, pr), band=band_level(fr, pr, f0),
                                    match=match(peaks(f, pm), peaks(fr, pr)))
            res["cases"][f"{lab}|{mode}"] = entry
    np.savez(OUT / "step5_curves.npz", **{"|".join(k): np.vstack(v) for k, v in curves.items()}, f0=f0)
    plot(f0)
    # change healthy -> damaged, measured vs reconstructed
    for mode in ("NM", "SM"):
        h = res["cases"][f"healthy|{mode}"]; d = res["cases"][f"damaged|{mode}"]
        res[f"shift_{mode}"] = dict(measured=match(h["measured_peaks"], d["measured_peaks"]),
                                    **{s: match(h[s]["peaks"], d[s]["peaks"]) for s in ("design", "staggered", "continuous")})
    for mode in ("NM", "SM"):
        h = res["cases"][f"healthy|{mode}"]; d = res["cases"][f"damaged|{mode}"]
        res[f"band_change_{mode}"] = dict(f0=f0, measured=d["measured_band"] - h["measured_band"],
                                          **{s: d[s]["band"] - h[s]["band"] for s in ("design", "staggered", "continuous")})
        print(mode, "band change (decades) at", f0, "Hz:", {k: round(v, 2) for k, v in res[f"band_change_{mode}"].items()})
    json.dump(res, open(OUT / f"step5_{pname}_{names[ch]}_{ds}.json", "w"), indent=1)
    for mode in ("NM", "SM"):
        print(mode, "NMSE:", {f"{lab}/{s}": round(res['cases'][f'{lab}|{mode}'][s]['nmse'], 4)
                               for lab in ("healthy", "damaged") for s in ("design", "staggered", "continuous")})
        for s in ("measured", "design", "staggered", "continuous"):
            print("  ", s, [(round(x["f_h"], 2), round(x["df"], 3), round(x["amp_ratio"], 2)) for x in res[f"shift_{mode}"][s]])


if __name__ == "__main__":
    if sys.argv[1] == "screen":
        screen()
    elif sys.argv[1] == "plot":
        plot(half=float(sys.argv[2]) if len(sys.argv) > 2 else 2.5)
    else:
        run(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
