# Energy-Aware Space–Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors

Accepted manuscript, code, and results for the paper by **Chung Truong-Thanh**<sup>1,2,\*</sup> (ORCID: [0000-0002-0103-9295](https://orcid.org/0000-0002-0103-9295), `chungtt@ntu.edu.vn`) and **Thanh Bui-Tien**<sup>1,3</sup> (ORCID: [0000-0002-4001-9246](https://orcid.org/0000-0002-4001-9246), `btthanh@utc.edu.vn`).

1. Faculty of Civil and Environmental Engineering, University of Transport and Communications, Hanoi, Vietnam
2. Faculty of Civil Engineering, Nha Trang University, 02 Nguyen Dinh Chieu, Khanh Hoa, Vietnam
3. Digital Twins for Smart Urban Spaces Research Group (R2026-UTC-02)

**Status:** Accepted for publication in *Structural Control and Health Monitoring* (Wiley).

## What the paper does

When some wireless sensors on a bridge have failed and the survivors must sleep part of the time to save battery, the sampling schedule of the survivors decides how well the failed sensors can be reconstructed. Correlations learned once from healthy records give a space–time Gaussian estimator whose predicted error can be computed for any schedule before it is used. Schedules are designed step by step under an energy budget that counts recorded samples plus a wake-up cost `c ≈ t_wake · f_s` read from hardware data sheets. The method is tested on the Hardanger Bridge (wind, 2 Hz) and the Hell Bridge Test Arena (shaker excitation, 100 Hz, damaged states).

## Repository layout

| Path | Content |
|---|---|
| `manuscript/R2/` | **Final accepted manuscript:** clean PDF (`vs4-r2.pdf`) and clean LaTeX source + figures (`source/vs4-r2.tex`, `source/*.png`) |
| `manuscript/R1/code/` | Complete analysis, schedule-design, figure, and table scripts for the accepted paper (see [`manuscript/R1/README.md`](manuscript/R1/README.md) for the exact figure/table-to-script map) |
| `manuscript/R1/results/` | Result JSON files and run logs for the revision experiments |
| `feasibility/results/` | Baseline experiment result JSON files and run logs reused by the scripts in `manuscript/R1/code/` (large `.npz` caches are not tracked) |

## Key scripts (`manuscript/R1/code/`)

| Script | Purpose |
|---|---|
| `r1_paths.py`, `r1_common.py`, `recoverability_core.py`, `fir_index.py`, `run_hbta.py` | Path configuration and shared helpers: failure patterns, Gaussian conditioning, spatial FIR filter, HBTA data loading |
| `burst_design.py`, `wake_cost_design.py`, `period_design.py` | Space–time covariance model, predicted error, greedy schedule design with wake-up cost, periodic schedules |
| `hbta_joint_test.py`, `nmsm_hbta.py`, `hybrid_hbta.py`, `feasibility_test.py` | Correlation versus sparsity (compressive sensing) comparisons |
| `cv_nugget.py`, `verify_nugget.py`, `hbta_nugget_diag.py`, `ridge_ablation_hbta.py`, `healthy_check_hbta.py` | Noise level selection and validation |
| `robustness_design.py`, `wake_consolidation_ablation.py`, `burst_law_analysis.py`, `energy_curve.py` | Robustness to extra failures, burst length law, energy savings at equal error |
| `r1_step1_band.py` – `r1_step8_runtime.py`, `r1_table_b5.py` | Frequency-band check, per-node energy drain & time-sharing, correlation baseline, per-state ranking, damage spectra (Fig. 7), window-length study, deep sleep at 100 Hz, computing-time scaling |
| `make_figures.py`, `make_tables.py` | Generate paper figures and summary tables |

## Reproducing

Python 3.12 with `numpy`, `scipy`, `h5py`, and `matplotlib`. Public benchmark data sets:

- **Hardanger Bridge:** Fenerci et al. (2021), *Data set from long-term wind and acceleration monitoring of the Hardanger Bridge*, J. Struct. Eng. 147(5):04721003, https://doi.org/10.1061/(ASCE)ST.1943-541X.0002997
- **Hell Bridge Test Arena (HBTA):** Svendsen et al. (2025), *A data set from an extensive experimental benchmark study of the HBTA bridge subject to imposed damage*, J. Struct. Eng. 151(12):04725004, https://doi.org/10.1061/JSENDH.STENG-14818

Data paths are configured in `manuscript/R1/code/r1_paths.py`. Large derived caches (`*.npz`, `*.h5`) are not tracked and are rebuilt by the scripts as documented in [`manuscript/R1/README.md`](manuscript/R1/README.md).

## Code availability

All code and result files required to reproduce the figures and tables of the accepted article are publicly available in this repository. Correspondence with the journal (cover letters, responses to reviewers) is kept locally and is not part of the repository.
