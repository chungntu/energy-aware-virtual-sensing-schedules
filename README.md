# Energy-Aware Space–Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors

Manuscript, code and results for the paper by **Chung Truong Thanh** (corresponding author, chungtt@ntu.edu.vn) and **Thanh Bui Tien**
(University of Transport and Communications, Hanoi; Nha Trang University).

**Status:** full manuscript and submission package ready (October 2026); target journal *Journal of Civil Structural Health Monitoring* (Springer).

## What the paper does

When some wireless sensors on a bridge have failed and the survivors must duty-cycle to save battery, the schedule of the survivors decides how well the
failed channels can be reconstructed. Correlations learned once from healthy records give a space–time minimum mean-square-error reconstruction whose
expected error, the index `r_cs`, can be computed for any schedule before deployment. Schedules are designed greedily under an energy budget that counts
recorded samples plus a wake-up cost `c ≈ t_wake · f_s` read from hardware data sheets. The method is validated on the Hardanger Bridge (wind, 2 Hz)
and the Hell Bridge Test Arena (shaker excitation, 100 Hz, damaged states).

## Repository layout

| Path | Content |
|---|---|
| `manuscript/latex/` | **Single working manuscript** `vs4.tex` → `vs4.pdf`; reference data `refs.bib`; `to_jcshm.py --bib-only` regenerates the reference list |
| `manuscript/figures/` | Figures 1–6 (PNG, SVG) and `journal/Fig1–6.tif` (600 dpi); captions in `captions.md` |
| `manuscript/tables/tables.md` | Tables 1–4 and B1 with sources |
| `manuscript/submission_JCSHM/` | Submission package (manuscript, figures, title page, cover letter, optional code ESM); rebuilt by `make_submission.py`; checklist `README_NOP_BAI.md` |
| `feasibility/code/` | All experiments: reconstruction priors, nugget cross-validation, schedule design (`burst_design.py`, `wake_cost_design.py`, `period_design.py`), robustness, burst-length analysis, `make_figures.py`, `make_tables.py` |
| `feasibility/results/` | Result JSON/Markdown summaries and run logs (large `.npz` caches are not tracked) |
| `FEASIBILITY_TEST.md` | Complete experiment log and decisions (Vietnamese), sections 0–19 |
| `PAPER_TOC.md` | Approved table of contents and readiness |
| `LITERATURE_related_work.md`, `CITATION_CHECK.md` | Literature review and citation audit |
| `un_use/` | Superseded concept, outlines, drafts, results from before the energy-accounting fix, partial runs, and the dropped Fig. 7 |

## Reproducing

Python 3.12 with `numpy`, `scipy`, `h5py`, `matplotlib`. Data:

- Hardanger Bridge: Fenerci et al. (2021), *Data set from long-term wind and acceleration monitoring of the Hardanger Bridge*, J. Struct. Eng. 147(5):04721003, https://doi.org/10.1061/(ASCE)ST.1943-541X.0002997
- Hell Bridge Test Arena: Svendsen et al. (2025), *A data set from an extensive experimental benchmark study of the HBTA bridge subject to imposed damage*, J. Struct. Eng. 151(12):04725004, https://doi.org/10.1061/JSENDH.STENG-14818

Local data paths are set at the top of the scripts. The Hardanger 2 Hz cache is built by the companion project; the HBTA caches
(`hbta_cov_cache.npz`, `hbta_nmsm_segments.npz`) are written by `hbta_joint_test.py` and `nmsm_hbta.py`.

```
cd feasibility/code
python rerun_accounting_fix.py     # schedule-design experiments (sections 11, 12, 14, 17 of FEASIBILITY_TEST.md)
python make_figures.py             # figures
python make_tables.py              # table values
cd ../../manuscript/latex && pdflatex vs4.tex
cd ../submission_JCSHM && python make_submission.py
```
