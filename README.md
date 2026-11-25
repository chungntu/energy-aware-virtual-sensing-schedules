# Energy-Aware Space–Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors

Manuscript, code and results for the paper by **Chung Truong Thanh** (corresponding author, chungtt@ntu.edu.vn) and **Thanh Bui Tien**
(University of Transport and Communications, Hanoi; Nha Trang University).

**Status:** submitted to *Structural Control and Health Monitoring* (Wiley) in October 2026; revised after the first round of
review (R1). **The current version of the manuscript, and the code that produces every figure and table of it, are in
[`manuscript/R1/`](manuscript/R1/README.md).** The folders below hold the submitted version, kept for reference.

## What the paper does

When some wireless sensors on a bridge have failed and the survivors must sleep part of the time to save battery, the sampling schedule of the
survivors decides how well the failed sensors can be reconstructed. Correlations learned once from healthy records give a space–time Gaussian
estimator whose predicted error can be computed for any schedule before it is used. Schedules are designed step by step under an energy budget
that counts recorded samples plus a wake-up cost `c ≈ t_wake · f_s` read from hardware data sheets. The method is tested on the Hardanger Bridge
(wind, 2 Hz) and the Hell Bridge Test Arena (shaker excitation, 100 Hz, damaged states).

## Repository layout

| Path | Content |
|---|---|
| `manuscript/R1/` | **Revised version (current):** manuscript `latex/vs4-r1.tex`, code, new results and figures; see its `README.md` |
| `manuscript/latex/` | Submitted manuscript `vs4.tex` → `vs4.pdf`; reference data `refs.bib`; `to_jcshm.py --bib-only` regenerates the reference list |
| `manuscript/figures/` | Figures (PNG, SVG) and `journal/Fig1–Fig10.tif` (600 dpi) |
| `manuscript/submission_SCHM/` | Submission package (manuscript, figures, title page, supplementary code); rebuilt by `make_submission.py` |
| `feasibility/code/` | All experiments and the figure/table scripts (see below) |
| `feasibility/results/` | Result JSON/Markdown summaries and run logs (large `.npz` caches are not tracked) |

## Code

| Script | Purpose |
|---|---|
| `recoverability_core.py`, `fir_index.py`, `run_hbta.py` | Shared helpers: failure patterns, Gaussian conditioning, spatial FIR filter, HBTA data loading |
| `burst_design.py` | Space–time covariance model, predicted error, step-by-step (greedy) schedule design, phase optimisation |
| `wake_cost_design.py`, `period_design.py` | Design with a wake-up cost; periodic schedules |
| `hbta_joint_test.py`, `nmsm_hbta.py`, `hybrid_hbta.py`, `feasibility_test.py` | Correlation versus sparsity (compressive sensing) comparisons |
| `cv_nugget.py`, `verify_nugget.py`, `hbta_nugget_diag.py`, `ridge_ablation_hbta.py`, `healthy_check_hbta.py` | Noise level selection and checks |
| `robustness_design.py`, `wake_consolidation_ablation.py`, `burst_law_analysis.py`, `energy_curve.py` | Robustness, burst length, energy at equal error |
| `rerun_accounting_fix.py`, `check_accounting_fix.py` | Rerun of the schedule-design experiments with the final energy model |
| `make_figures.py`, `make_tables.py` | Figures and table values of the paper |

## Reproducing

Python 3.12 with `numpy`, `scipy`, `h5py`, `matplotlib`. Data:

- Hardanger Bridge: Fenerci et al. (2021), *Data set from long-term wind and acceleration monitoring of the Hardanger Bridge*, J. Struct. Eng. 147(5):04721003, https://doi.org/10.1061/(ASCE)ST.1943-541X.0002997
- Hell Bridge Test Arena: Svendsen et al. (2025), *A data set from an extensive experimental benchmark study of the HBTA bridge subject to imposed damage*, J. Struct. Eng. 151(12):04725004, https://doi.org/10.1061/JSENDH.STENG-14818

Data inputs:

- `feasibility/data/cache/hardanger_timeseries_2hz.npz` (not tracked, 168 MB): the 30-min LowFreq records of the Hardanger data set at 2 Hz,
  with keys `Y` (records × 20 nodes × 2 axes (y, z) × 3600 samples, m/s²), `present` (records × nodes), `source`, `filename`, `start`,
  `V_ref`, `Iu_ref`, `regime` (record metadata), `positions` (node coordinates), `nodes`, `fs`.
- HBTA: the path `H5` to `data_100Hz.h5` is set at the top of `run_hbta.py` and `make_figures.py`. The HBTA caches
  (`results/hbta_cov_cache.npz`, `results/hbta_nmsm_segments.npz`) are written by `hbta_joint_test.py` and `nmsm_hbta.py`.

Section numbers in code comments refer to the authors' internal experiment log, not to the paper.

```
cd feasibility/code
python rerun_accounting_fix.py     # schedule-design experiments
python energy_curve.py             # energy at equal error
python make_figures.py 1 structures 3 4 5 rec 6 energy
python make_tables.py
cd ../../manuscript/latex && pdflatex vs4.tex && pdflatex vs4.tex
cd ../submission_SCHM && python make_submission.py
```

The commands above reproduce the submitted version. For the revised version, see `manuscript/R1/README.md`; its
`code/` folder contains the same scripts, with paths set in `r1_paths.py`, together with the new scripts of the revision.

## Code availability

The repository will be made public upon acceptance of the article. Correspondence with the journal (cover letters,
responses to the reviewers) is not part of the repository.
