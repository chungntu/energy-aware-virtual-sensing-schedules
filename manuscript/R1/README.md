# R1 — revision after the first round of review (STC-26-00649, *Structural Control and Health Monitoring*)

This folder holds everything produced for the revised manuscript: code, results, figures, the LaTeX source and the
response to the reviewers. The data and the results of the submitted version (`feasibility/`) are only read, never
modified.

## Folder layout

| Folder | Content |
|---|---|
| `code/` | Copy of `feasibility/code` plus the new scripts of the revision (`r1_*.py`). All paths are set in `r1_paths.py`: the original data and results are read from `feasibility/`, new results are written to `R1/results/`, new figures to `R1/figures/`. |
| `results/` | New results (`results/r1/`, JSON) and the HBTA caches copied from the original project. |
| `figures/` | Figures used by `latex/vs4-r1.tex`. |
| `latex/` | `vs4-r1.tex`: revised manuscript (changes highlighted in yellow); `vs4_submitted.tex/.pdf`: the submitted version, kept for comparison; `refs.bib`. |
| `response/` | Response to the reviewers, built from `response_letter-r1.src.tex` by `make_letter-r1.py`. |
| `submission/` | Files for the submission system (title page, cover letter). |

## New results of the revision and the scripts that produce them

| Result in the revised manuscript | Reviewer comment | Script (in `code/`) |
|---|---|---|
| Section 4.1: frequency band of the 2 Hz Hardanger records | 2.6 | `r1_step1_band.py` |
| Section 5.2 and Figure 7: measured and reconstructed spectra, healthy and damaged (HBTA, AL21, DS8) | 2.1 | `r1_step5_spectra.py` (`python r1_step5_spectra.py plot 2.5` draws the figure) |
| Section 5.2 and Table D1: ranking of schedules on single damaged records | 2.5 | `r1_step4_ranking.py` |
| Section 5.4 and Table 3, column `Correlation/design`: correlation-based node selection | 2.4 | `r1_step3_corr_baseline.py` |
| Section 5.4: several bursts per node (`runs_greedy_c`) | 1.4 | `wake_cost_design.py` (results of the submitted version) |
| Section 5.4 and Table E1: deep sleep at 100 Hz ($c=90$, 200) | 1.5 | `r1_step7_deepsleep.py` |
| Section 5.5 and Table F1: energy of the busiest node; time sharing between schedules | 2.2 | `r1_step2_node_energy.py`, `r1_step2b_timeshare.py`, `r1_table_b5.py` (table) |
| Section 3.3 and Table B1: computing time and scaling | 1.6 | `r1_step8_runtime.py` |
| Section 4.1 and Table C1: length of the estimation window | 2.6 | `r1_step6_window.py` |

The figures and tables of the submitted version are produced by `make_figures.py` and `make_tables.py`. Shared
functions of the new scripts are in `r1_common.py`.

## Data

The Hardanger Bridge monitoring data (Fenerci et al., 2021) and the Hell Bridge Test Arena benchmark data
(Svendsen et al., 2025) are public; see the Data Availability Statement of the manuscript and the top-level `README.md`.
The location of the HBTA file is set in `code/r1_paths.py` (`HBTA_H5`) and `code/run_hbta.py` (`H5`), and must be
adapted to the local copy.

Large derived caches (`*.npz`) are not tracked and are rebuilt from the public data:

- `feasibility/data/cache/hardanger_timeseries_2hz.npz`: the Hardanger records at 2 Hz (see the top-level `README.md`);
- `results/hbta_cov_cache.npz`: lagged covariances of the healthy HBTA records, written by `hbta_joint_test.py`
  (to `code/out/`; copy it to `results/`);
- `results/hbta_nmsm_segments.npz` and `results/hbta_test_segments.npz`: HBTA test records, written by `nmsm_hbta.py`
  and `hybrid_hbta.py`.

The results of the submitted version that the new scripts reuse (for example `feasibility/results/wake_parts/`) are
tracked.

## Building the manuscript and the response

The manuscript uses `lua-ul` for the yellow highlighting and must be compiled with **LuaLaTeX**:

```
cd latex
lualatex vs4-r1.tex
lualatex vs4-r1.tex
```

The response is built after the manuscript, because `make_letter-r1.py` reads `vs4-r1.aux`. Every line
`%%QUOTE: <start of a highlighted passage>` in `response_letter-r1.src.tex` is replaced by that passage, copied word
for word from `vs4-r1.tex`, with cross-references and citations turned into numbers:

```
cd response
python make_letter-r1.py
lualatex response_letter-r1.tex
lualatex response_letter-r1.tex
```

A clean version without highlighting is obtained by replacing, in `vs4-r1.tex`, the line
`\newcommand{\rev}[1]{\highLight[yellow]{#1}}` with `\newcommand{\rev}[1]{#1}`.
