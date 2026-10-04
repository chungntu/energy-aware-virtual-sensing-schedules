
**y_lateral** (median over 5 outage patterns: nina_real, one_side_east, random_0, random_1, random_2)

| Sampling | q | r_cs | gauss_joint | interp_fir_rt | seq_gauss_fir | somp_fir | cs_dct_fir (original) | gauss_spatial | ratio best fair / gauss_joint (min–max over patterns) |
|---|---|---|---|---|---|---|---|---|---|
| random | 0.5 | 0.008 | **0.006** | 0.075 | 0.065 | 0.222 | 0.30 | 0.32 | 10.9× (5.4–13.9) |
| random | 0.25 | 0.027 | **0.021** | 0.177 | 0.201 | 0.456 | 0.82 | 0.58 | 8.1× (5.9–8.5) |
| random | 0.1 | 0.085 | **0.073** | 0.370 | 0.422 | 0.843 | 1.45 | 0.79 | 5.0× (4.2–5.3) |
| burst_stag | 0.5 | 0.013 | **0.009** | 0.172 | 0.120 | 0.392 | 0.76 | 0.31 | 12.3× (8.9–20.5) |
| burst_stag | 0.25 | 0.036 | **0.031** | 0.321 | 0.317 | 1.146 | 1.44 | 0.56 | 9.2× (6.7–10.9) |
| burst_stag | 0.1 | 0.117 | **0.108** | 0.566 | 0.599 | 2.117 | 2.16 | 0.81 | 5.3× (4.0–5.5) |
| burst_sync | 0.5 | 0.056 | **0.055** | 0.241 | 0.124 | 0.578 | 0.73 | 0.52 | 2.3× (2.1–2.5) |
| burst_sync | 0.25 | 0.113 | **0.113** | 0.434 | 0.343 | 1.149 | 1.40 | 0.77 | 2.9× (2.7–3.3) |
| burst_sync | 0.1 | 0.212 | **0.207** | 0.634 | 0.616 | 1.731 | 1.98 | 0.91 | 3.0× (2.5–3.1) |

Schedule effect (gauss_joint NMSE ratio vs random; r_cs ratio in brackets), median over patterns:

| q | burst_stag / random | burst_sync / random |
|---|---|---|
| 0.5 | 1.29 [1.45] | 8.27 [6.77] |
| 0.25 | 1.43 [1.34] | 5.34 [4.21] |
| 0.1 | 1.46 [1.37] | 2.76 [2.41] |

r_cs orders sync vs stag correctly in 15/15 (pattern, q) cells.

**z_vertical** (median over 5 outage patterns: nina_real, one_side_east, random_0, random_1, random_2)

| Sampling | q | r_cs | gauss_joint | interp_fir_rt | seq_gauss_fir | somp_fir | cs_dct_fir (original) | gauss_spatial | ratio best fair / gauss_joint (min–max over patterns) |
|---|---|---|---|---|---|---|---|---|---|
| random | 0.5 | 0.039 | **0.027** | 0.152 | 0.351 | 0.532 | 1.41 | 0.73 | 5.3× (3.9–5.7) |
| random | 0.25 | 0.112 | **0.084** | 0.342 | 0.766 | 1.229 | 2.76 | 0.88 | 4.1× (3.9–4.6) |
| random | 0.1 | 0.274 | **0.214** | 0.636 | 1.012 | 2.059 | 3.46 | 0.94 | 2.9× (2.7–3.0) |
| burst_stag | 0.5 | 0.053 | **0.039** | 0.226 | 0.552 | 0.842 | 1.91 | 0.73 | 5.8× (4.5–6.8) |
| burst_stag | 0.25 | 0.127 | **0.101** | 0.413 | 0.849 | 2.705 | 3.10 | 0.87 | 4.0× (3.9–4.1) |
| burst_stag | 0.1 | 0.332 | **0.285** | 0.674 | 1.066 | 3.396 | 4.11 | 0.95 | 2.4× (2.3–2.6) |
| burst_sync | 0.5 | 0.135 | **0.111** | 0.311 | 0.268 | 0.656 | 1.27 | 0.71 | 2.3× (2.2–2.6) |
| burst_sync | 0.25 | 0.262 | **0.230** | 0.494 | 0.543 | 1.235 | 2.44 | 0.86 | 2.1× (1.9–2.3) |
| burst_sync | 0.1 | 0.423 | **0.386** | 0.667 | 0.790 | 1.780 | 3.76 | 0.94 | 1.8× (1.7–1.9) |

Schedule effect (gauss_joint NMSE ratio vs random; r_cs ratio in brackets), median over patterns:

| q | burst_stag / random | burst_sync / random |
|---|---|---|
| 0.5 | 1.28 [1.29] | 4.09 [3.29] |
| 0.25 | 1.23 [1.19] | 3.03 [2.62] |
| 0.1 | 1.23 [1.21] | 1.74 [1.60] |

r_cs orders sync vs stag correctly in 15/15 (pattern, q) cells.

**Overall:** gauss_joint beats every other method in 90/90 cells; ratio to best other method median 4.0× (range 1.7–20.5×). Spearman(r_cs, gauss_joint NMSE) over all 90 cells = 0.990; median NMSE / r_cs = 0.85.
