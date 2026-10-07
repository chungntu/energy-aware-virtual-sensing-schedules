"""Assemble the Structural Control and Health Monitoring (Wiley) submission package from the single working manuscript.

Source of truth: ../latex/vs4.tex (+ ../figures/*.png and journal/Fig*.tif). This script copies, never edits, the
manuscript, so re-run it after every change to vs4.tex.  Output folders:
  01_Manuscript/        vs4.tex (self-contained: figures in the same folder, no table of contents), vs4.pdf, fig*.png
  02_Figures/           Fig1.tif ... Fig10.tif (600 dpi, LZW)
  03_Title_Page/        title_page.tex, title_page.pdf
  04_Cover_Letter/      cover_letter.tex, cover_letter.pdf
  05_Supplementary/     ESM_1_code.zip (committed code and result files of the git repository, optional upload)
  SCHM_source_files.zip  everything the portal asks for as editable source (manuscript .tex + figures)
"""
from __future__ import annotations

import io
import re
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                     # VS4 project folder
LATEX = ROOT / "manuscript" / "latex"
FIGS = ROOT / "manuscript" / "figures"
PNGS = ["fig1_problem", "fig2_schedule_families", "fig_hardanger", "fig_hbta", "fig3_reconstruction_prior",
        "fig4_index_accuracy", "fig5_schedules_c0", "fig6_reconstruction_example", "fig7_wakeup_cost", "fig8_energy_curve"]
TOC_BLOCK = re.compile(r"\\bigskip\n\\hrule\n.*?\\tableofcontents.*?\\hrule\n\\bigskip\n", re.S)

ESM_README = """# Online Resource 1: code and results

Code for "Energy-Aware Space-Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors"
(Structural Control and Health Monitoring), by Chung Truong Thanh (corresponding author, chungtt@ntu.edu.vn) and Thanh Bui Tien.

Contents (exported from the git repository of the study):

- `feasibility/code/`: all experiments and the scripts that draw the figures and compute the tables. Main entry points:
  `burst_design.py` (space-time covariance model, predicted error, step-by-step schedule design),
  `wake_cost_design.py` and `period_design.py` (design with a wake-up cost), `robustness_design.py`, `energy_curve.py`,
  `hbta_joint_test.py` and `nmsm_hbta.py` (correlation versus compressive sensing), `make_figures.py`, `make_tables.py`.
- `feasibility/results/`: result files (JSON) and run logs from which the figures and tables are drawn.

Requirements: Python 3.12 with numpy, scipy, h5py and matplotlib.

Data (public):
- Hardanger Bridge: Fenerci et al. (2021), J. Struct. Eng. 147(5):04721003, https://doi.org/10.1061/(ASCE)ST.1943-541X.0002997.
  The scripts read the 2 Hz LowFreq records from `feasibility/data/cache/hardanger_timeseries_2hz.npz` with keys
  `Y` (records x 20 nodes x 2 axes (y, z) x 3600 samples, m/s^2), `present` (records x nodes), `positions`, `nodes`, `fs`
  and record metadata (`source`, `filename`, `start`, `V_ref`, `Iu_ref`, `regime`).
- Hell Bridge Test Arena: Svendsen et al. (2025), J. Struct. Eng. 151(12):04725004, https://doi.org/10.1061/JSENDH.STENG-14818.
  Set the path `H5` to `data_100Hz.h5` at the top of `run_hbta.py` and `make_figures.py`.

Reproducing: run the experiment scripts in `feasibility/code`, then `python make_figures.py 1 structures 3 4 5 rec 6 energy`
and `python make_tables.py`. With the result files supplied, the figures and tables can be redrawn without rerunning the experiments.
Section numbers in code comments refer to the authors' experiment log, not to the paper.
"""


def pdflatex(folder: Path, name: str, runs: int = 2) -> None:
    for _ in range(runs):
        subprocess.run(["pdflatex", "-interaction=nonstopmode", f"{name}.tex"], cwd=folder,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = (folder / f"{name}.log").read_text(encoding="latin-1")
    errors = [l for l in log.splitlines() if l.startswith("!")]
    assert not errors, f"{name}: {errors[:3]}"
    for ext in ("aux", "log", "out", "toc"):
        (folder / f"{name}.{ext}").unlink(missing_ok=True)


def main() -> None:
    d1 = HERE / "01_Manuscript"; d1.mkdir(exist_ok=True)
    for f in d1.iterdir():
        f.unlink()
    tex = (LATEX / "vs4.tex").read_text(encoding="utf-8").replace(r"\graphicspath{{../figures/}}", r"\graphicspath{{./}}")
    tex, n = TOC_BLOCK.subn(lambda m: "\\bigskip\n", tex)
    assert n == 1, "table of contents block not found"
    tex = "".join(l for l in tex.splitlines(keepends=True) if not l.lstrip().startswith("% TODO"))
    (d1 / "vs4.tex").write_text(tex, encoding="utf-8")
    for n in PNGS:
        shutil.copy2(FIGS / f"{n}.png", d1 / f"{n}.png")
    pdflatex(d1, "vs4", runs=3)

    d2 = HERE / "02_Figures"; d2.mkdir(exist_ok=True)
    for f in d2.glob("*.tif"):
        f.unlink()
    for f in sorted((FIGS / "journal").glob("Fig*.tif")):
        shutil.copy2(f, d2 / f.name)

    for sub, name in (("03_Title_Page", "title_page"), ("04_Cover_Letter", "cover_letter")):
        d = HERE / sub; d.mkdir(exist_ok=True)
        shutil.copy2(HERE / "src" / f"{name}.tex", d / f"{name}.tex")
        pdflatex(d, name)

    # committed code and results only (git archive), so local notes, drafts and data caches never enter the package
    d5 = HERE / "05_Supplementary"; d5.mkdir(exist_ok=True)
    tar = subprocess.run(["git", "archive", "--format=tar", "HEAD", "feasibility/code", "feasibility/results"],
                         cwd=ROOT, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t, zipfile.ZipFile(d5 / "ESM_1_code.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for m in t.getmembers():
            if m.isfile():
                z.writestr(f"ESM_1_code/{m.name}", t.extractfile(m).read())
        z.writestr("ESM_1_code/README.md", ESM_README)

    with zipfile.ZipFile(HERE / "SCHM_source_files.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(d1 / "vs4.tex", "vs4.tex")
        for n in PNGS:
            z.write(d1 / f"{n}.png", f"{n}.png")
    print("package ready:", HERE)


if __name__ == "__main__":
    main()
