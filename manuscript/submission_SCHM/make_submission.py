"""Assemble the Structural Control and Health Monitoring (Wiley) submission package from the single working manuscript.

Source of truth: ../latex/vs4.tex (+ ../figures/*.png and journal/Fig*.tif). This script copies, never edits, the
manuscript, so re-run it after every change to vs4.tex.  Output folders:
  01_Manuscript/        vs4.tex (self-contained: figures in the same folder), vs4.pdf, fig*.png
  02_Figures/           Fig1.tif ... Fig8.tif (600 dpi, LZW)
  03_Title_Page/        title_page.tex, title_page.pdf
  04_Cover_Letter/      cover_letter.tex, cover_letter.pdf
  05_Supplementary/     ESM_1_code.zip (analysis code, optional upload)
  SCHM_source_files.zip  everything the portal asks for as editable source (manuscript .tex + figures)
"""
from __future__ import annotations

import shutil
import subprocess
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                     # VS4 project folder
LATEX = ROOT / "manuscript" / "latex"
FIGS = ROOT / "manuscript" / "figures"
CODE = ROOT / "feasibility" / "code"
PNGS = ["fig1_problem", "fig2_schedule_families", "fig3_reconstruction_prior", "fig4_index_accuracy",
        "fig5_schedules_c0", "fig6_reconstruction_example", "fig7_wakeup_cost", "fig8_energy_curve"]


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
    tex = (LATEX / "vs4.tex").read_text(encoding="utf-8").replace(r"\graphicspath{{../figures/}}", r"\graphicspath{{./}}")
    (d1 / "vs4.tex").write_text(tex, encoding="utf-8")
    for n in PNGS:
        shutil.copy2(FIGS / f"{n}.png", d1 / f"{n}.png")
    pdflatex(d1, "vs4", runs=3)

    d2 = HERE / "02_Figures"; d2.mkdir(exist_ok=True)
    for f in sorted((FIGS / "journal").glob("Fig*.tif")):
        shutil.copy2(f, d2 / f.name)

    for sub, name in (("03_Title_Page", "title_page"), ("04_Cover_Letter", "cover_letter")):
        d = HERE / sub; d.mkdir(exist_ok=True)
        shutil.copy2(HERE / "src" / f"{name}.tex", d / f"{name}.tex")
        pdflatex(d, name)

    d5 = HERE / "05_Supplementary"; d5.mkdir(exist_ok=True)
    with zipfile.ZipFile(d5 / "ESM_1_code.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(CODE.glob("*.py")):
            z.write(f, f"code/{f.name}")
        z.writestr("code/README.txt",
                   "Online Resource 1 - analysis code for 'Energy-Aware Space-Time Sampling Schedules for Virtual Sensing "
                   "with Failed and Battery-Limited Wireless Sensors' (Structural Control and Health Monitoring).\n"
                   "Authors: Chung Truong Thanh (corresponding, chungtt@ntu.edu.vn), Thanh Bui Tien.\n"
                   "Python 3.12 with numpy, scipy, h5py, matplotlib. Schedule design: burst_design.py, wake_cost_design.py, "
                   "period_design.py (greedy_period), robustness_design.py; figures make_figures.py; tables make_tables.py.\n"
                   "Data: Hardanger Bridge data set (Fenerci et al. 2021, doi:10.1061/(ASCE)ST.1943-541X.0002997) and "
                   "HBTA data set (Svendsen et al. 2025, doi:10.1061/JSENDH.STENG-14818); paths to local caches are set "
                   "at the top of each script.\n")

    with zipfile.ZipFile(HERE / "SCHM_source_files.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(d1 / "vs4.tex", "vs4.tex")
        for n in PNGS:
            z.write(d1 / f"{n}.png", f"{n}.png")
    print("package ready:", HERE)


if __name__ == "__main__":
    main()
