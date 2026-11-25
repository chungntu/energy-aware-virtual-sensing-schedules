"""Assemble the revision (R1) package for Structural Control and Health Monitoring from the single working draft.

Source of truth: ../latex/vs4-r1.tex (+ ../figures/*.png), ../response/response_letter-r1.pdf (build it first with
make_letter-r1.py), src/title_page.tex, the 600-dpi artwork in ../../figures/journal (submitted version) and
../figures/journal (new in R1).  This script copies, never edits, its sources; re-run it after every change.
Output folders (not tracked by git; the response to the reviewers stays local):
  01_Manuscript_clean/        vs4-r1.tex (no highlighting, no table of contents, compiles with pdfLaTeX), figures, vs4-r1.pdf
  02_Manuscript_highlighted/  vs4-r1_highlighted.pdf (changes highlighted in yellow)
  03_Response_to_Reviewers/   response_letter-r1.pdf; response_letter-r1_with_highlighted_manuscript.pdf (for upload)
  04_Figures/                 Fig1.tif ... Fig11.tif (600 dpi), numbered as in the revised manuscript
  05_Title_Page/              title_page.tex, title_page.pdf
  06_Supplementary/           ESM_1_code.zip (code and results tracked by git, optional upload)
  07_Cover_Letter/            cover_letter-r1.pdf (from src/cover_letter-r1.tex, which stays local)
  SCHM_source_files.zip       clean manuscript source (tex + figures)
"""
from __future__ import annotations

import re
import shutil
import subprocess
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
R1 = HERE.parent
ROOT = R1.parents[1]                                   # project folder (git repository)
TEX = R1 / "latex" / "vs4-r1.tex"
FIGS = R1 / "figures"
ART_OLD = ROOT / "manuscript" / "figures" / "journal"  # artwork of the submitted version, read only
ART_NEW = FIGS / "journal"                             # artwork new in R1
# artwork file of each figure (by its PNG name); numbers of the submitted version, renumbered below by order of use
ARTWORK = {"fig1_problem": ART_OLD / "Fig1.tif", "fig2_schedule_families": ART_OLD / "Fig2.tif",
           "fig_hardanger": ART_OLD / "Fig3.tif", "fig_hbta": ART_OLD / "Fig4.tif",
           "fig3_reconstruction_prior": ART_OLD / "Fig5.tif", "fig4_index_accuracy": ART_OLD / "Fig6.tif",
           "fig_spectra-r1": ART_NEW / "Fig7_spectra-r1.tif", "fig5_schedules_c0": ART_OLD / "Fig7.tif",
           "fig6_reconstruction_example": ART_OLD / "Fig8.tif", "fig7_wakeup_cost": ART_OLD / "Fig9.tif",
           "fig8_energy_curve": ART_OLD / "Fig10.tif"}
TOC_BLOCK = re.compile(r"\\bigskip\n\\hrule\n\\vspace\{0.5em\}\n\\setcounter\{tocdepth\}.*?\\tableofcontents.*?\\hrule\n\\bigskip\n", re.S)
HIGHLIGHT = "\\usepackage{luacolor,lua-ul}\n\\newcommand{\\rev}[1]{\\highLight[yellow]{#1}}"

ESM_README = """# Online Resource 1: code and results (revised version)

Code for "Energy-Aware Space-Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors"
(Structural Control and Health Monitoring), by Chung Truong Thanh (corresponding author, chungtt@ntu.edu.vn) and Thanh Bui Tien.

Contents (exported from the git repository of the study):

- `manuscript/R1/code/`: all experiments and the scripts that draw the figures and compute the tables of the revised
  manuscript. `manuscript/R1/README.md` maps every result of the revision to the script that produces it.
- `manuscript/R1/results/`: new result files (JSON) and run logs of the revision.
- `feasibility/results/`: result files of the submitted version, reused by the scripts.

Requirements: Python 3.12 with numpy, scipy, h5py and matplotlib.

Data (public): Hardanger Bridge, Fenerci et al. (2021), J. Struct. Eng. 147(5):04721003,
https://doi.org/10.1061/(ASCE)ST.1943-541X.0002997; Hell Bridge Test Arena, Svendsen et al. (2025), J. Struct. Eng.
151(12):04725004, https://doi.org/10.1061/JSENDH.STENG-14818. Data paths are set in `manuscript/R1/code/r1_paths.py`;
large derived caches are rebuilt by the scripts, as described in `manuscript/R1/README.md`.
Section numbers in code comments refer to the authors' experiment log, not to the paper.
"""


def latex(folder: Path, name: str, engine: str = "pdflatex", runs: int = 3) -> None:
    for _ in range(runs):
        subprocess.run([engine, "-interaction=nonstopmode", f"{name}.tex"], cwd=folder,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = (folder / f"{name}.log").read_text(encoding="latin-1")
    errors = [l for l in log.splitlines() if l.startswith("!")]
    assert not errors, f"{name}: {errors[:3]}"
    assert "Rerun to get" not in log, f"{name}: cross-references not settled"
    for ext in ("aux", "log", "out", "toc"):
        (folder / f"{name}.{ext}").unlink(missing_ok=True)


def fresh(name: str) -> Path:
    d = HERE / name
    d.mkdir(exist_ok=True)
    for f in d.iterdir():          # empty the folder (Windows may refuse to remove the folder itself)
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    return d


def main() -> None:
    src = TEX.read_text(encoding="utf-8").replace(r"\graphicspath{{../figures/}}", r"\graphicspath{{./}}")
    src, n = TOC_BLOCK.subn(lambda m: "\\bigskip\n", src)   # a function, so that "\b" is not read as an escape
    assert n == 1, "table of contents block not found"
    src = "".join(l for l in src.splitlines(keepends=True) if not l.lstrip().startswith("% TODO"))
    assert HIGHLIGHT in src, "highlight definition not found"
    figs = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]*)\.png\}", src)
    assert sorted(figs) == sorted(ARTWORK), f"figures and artwork differ: {sorted(set(figs) ^ set(ARTWORK))}"

    # 01: clean manuscript (no highlighting; pdfLaTeX, as the journal may compile the source)
    d1 = fresh("01_Manuscript_clean")
    clean = src.replace(HIGHLIGHT, "\\newcommand{\\rev}[1]{#1}")
    clean = re.sub(r"% Revision R1:.*\n% Compile with LuaLaTeX.*\n", "", clean)
    (d1 / "vs4-r1.tex").write_text(clean, encoding="utf-8")
    for f in figs:
        shutil.copy2(FIGS / f"{f}.png", d1 / f"{f}.png")
    latex(d1, "vs4-r1")

    # 02: highlighted manuscript (LuaLaTeX for lua-ul); only the PDF is kept
    d2 = fresh("02_Manuscript_highlighted")
    (d2 / "vs4-r1_highlighted.tex").write_text(src, encoding="utf-8")
    for f in figs:
        shutil.copy2(FIGS / f"{f}.png", d2 / f"{f}.png")
    latex(d2, "vs4-r1_highlighted", engine="lualatex")
    for f in d2.iterdir():
        if f.suffix != ".pdf":
            f.unlink()

    # 03: response to the reviewers (built by ../response/make_letter-r1.py)
    d3 = fresh("03_Response_to_Reviewers")
    letter = R1 / "response" / "response_letter-r1.pdf"
    assert letter.stat().st_mtime >= TEX.stat().st_mtime, "response letter is older than the manuscript: rebuild it"
    shutil.copy2(letter, d3 / letter.name)
    # the portal has one Author Response file and no slot for a marked copy: response followed by the highlighted manuscript
    import pymupdf
    both = pymupdf.open(letter)
    both.insert_pdf(pymupdf.open(d2 / "vs4-r1_highlighted.pdf"))
    both.save(d3 / "response_letter-r1_with_highlighted_manuscript.pdf", garbage=3, deflate=True)

    # 04: artwork, numbered as in the revised manuscript
    d4 = fresh("04_Figures")
    for k, f in enumerate(figs, 1):
        shutil.copy2(ARTWORK[f], d4 / f"Fig{k}.tif")

    # 05: title page
    d5 = fresh("05_Title_Page")
    shutil.copy2(HERE / "src" / "title_page.tex", d5 / "title_page.tex")
    latex(d5, "title_page", runs=2)

    # 07: cover letter of the revision (src/cover_letter-r1.tex, kept local only)
    d7 = fresh("07_Cover_Letter")
    shutil.copy2(HERE / "src" / "cover_letter-r1.tex", d7 / "cover_letter-r1.tex")
    latex(d7, "cover_letter-r1", runs=2)
    (d7 / "cover_letter-r1.tex").unlink()

    # 06: files tracked by git only (current working copy): no notes, letters or data caches
    d6 = fresh("06_Supplementary")
    tracked = subprocess.run(["git", "ls-files", "-z", "--", "manuscript/R1/code", "manuscript/R1/results",
                              "manuscript/R1/README.md", "feasibility/results"],
                             cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    with zipfile.ZipFile(d6 / "ESM_1_code.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name in filter(None, tracked):
            z.write(ROOT / name, f"ESM_1_code/{name}")
        z.writestr("ESM_1_code/README.md", ESM_README)

    with zipfile.ZipFile(HERE / "SCHM_source_files.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(d1 / "vs4-r1.tex", "vs4-r1.tex")
        for f in figs:
            z.write(d1 / f"{f}.png", f"{f}.png")
    print("package ready:", HERE)
    for k, f in enumerate(figs, 1):
        print(f"  Fig{k}.tif  <-  {ARTWORK[f].relative_to(ROOT)}")


if __name__ == "__main__":
    main()
