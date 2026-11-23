"""R1 step 1 (R2.6): frequency band retained in the Hardanger 2 Hz records.

1. Compare the cache (hardanger_timeseries_2hz.npz) with the original 2 Hz LowFreq .mat file of the same record
   (Storm Ole): is the cache the published 2 Hz file as is (apart from mean removal in the scripts)?
2. Welch PSD of the 26 blind storm records (Ole, Urd), mean removed as in the experiments, per direction:
   frequencies below which 50/90/99 % of the variance lies, and the main spectral peaks.
Output: R1/results/r1/step1_band.json and R1/figures/step1_band-r1.png
"""
from __future__ import annotations

import io
import json
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy.io as sio
from scipy.signal import find_peaks, welch

from r1_paths import FIG, ORIG_DATA, RES

RAW = r"E:\09 VERY BIG DATA\03_Bridge_Hardanger_Suspension\Events_StormOle_LowFreq.zip"
OUT = RES / "r1"; OUT.mkdir(parents=True, exist_ok=True)

c = dict(np.load(ORIG_DATA / "cache" / "hardanger_timeseries_2hz.npz", allow_pickle=True))
Y, present, src, fnames, nodes = c["Y"], c["present"], c["source"], [str(f) for f in c["filename"]], [str(x) for x in c["nodes"]]
print("cache nodes:", nodes[:6], "... fs =", c["fs"])

# ---- 1. cache vs original file
z = zipfile.ZipFile(RAW)
name = z.namelist()[1]; base = name.split("/")[-1]
rec = sio.loadmat(io.BytesIO(z.read(name)), squeeze_me=True, struct_as_record=False)["recording"]
ir = fnames.index(base)
cmp = {}
for s in rec.sensor:
    if s.sensor_name not in nodes:
        continue
    k = nodes.index(s.sensor_name)
    comps = [str(x) for x in s.component_names]
    for ax, lab in ((0, "y"), (1, "z")):
        col = [i for i, cn in enumerate(comps) if cn.lower().startswith(lab)]
        if not col:
            continue
        raw = np.asarray(s.data[:, col[0]], float); ca = np.asarray(Y[ir, k, ax], float)   # file in g, cache in m/s2
        nmin = len(ca); a = raw[:nmin]
        scale = float(np.dot(a - a.mean(), ca - ca.mean()) / np.dot(a - a.mean(), a - a.mean()))
        resid = (ca - ca.mean()) - scale * (a - a.mean())
        cmp[f"{s.sensor_name}|{lab}"] = dict(scale=scale, corr=float(np.corrcoef(a, ca)[0, 1]),
                                             rel_residual=float(np.std(resid) / np.std(ca)), raw_len=len(raw), cache_len=nmin,
                                             units=str(s.component_units[col[0]]))
print("record:", base, " components:", comps)
for k, v in list(cmp.items())[:6]:
    print(" ", k, v)

# ---- 2. PSD of the blind storm records
full = present.all(axis=1)
te = np.flatnonzero(np.isin(src, ["StormOle", "StormUrd"]) & full)
fs = float(c["fs"]); res = dict(record_compared=base, comparison=cmp, n_test_records=int(len(te)))
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
for ax, lab, a in ((0, "lateral (y)", axs[0]), (1, "vertical (z)", axs[1])):
    P = []
    for r in te:
        X = Y[r, :, ax].astype(float); X = X - np.nanmean(X, axis=1, keepdims=True)
        f, p = welch(np.nan_to_num(X), fs=fs, nperseg=512, axis=1); P.append(p.mean(axis=0))
    P = np.mean(P, axis=0); cum = np.cumsum(P) / np.sum(P)
    q = {f"f{int(100 * t)}": float(f[np.searchsorted(cum, t)]) for t in (0.5, 0.9, 0.99)}
    pk, _ = find_peaks(P, prominence=0.05 * P.max())
    top = sorted(pk, key=lambda i: -P[i])[:6]
    res[lab] = dict(**q, peaks_hz=[round(float(f[i]), 3) for i in sorted(top)], share_above_0p8hz=float(1 - cum[np.searchsorted(f, 0.8)]))
    a.semilogy(f, P, lw=1); a.set_xlabel("Frequency (Hz)"); a.set_title(lab, fontsize=9); a.set_xlim(0, 1)
    for t in (0.9, 0.99):
        a.axvline(q[f"f{int(100 * t)}"], ls=":", c="grey")
    print(lab, res[lab])
axs[0].set_ylabel("PSD, mean over nodes")
fig.tight_layout(); fig.savefig(FIG / "step1_band-r1.png", dpi=150)
json.dump(res, open(OUT / "step1_band.json", "w"), indent=1)
