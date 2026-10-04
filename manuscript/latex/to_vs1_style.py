"""Convert vs4.tex to the house style of the VS1 manuscript (KW51, MSSP submission):
article 11pt, 1in margins, authblk authors, keywords line, table of contents between rules, numeric \\cite,
hand-formatted thebibliography in citation order (generated here from refs.bib), Acknowledgements and
Data and code availability sections.  Run once; afterwards edit vs4.tex directly (refs.bib stays the source of
reference data and this script can regenerate the bibliography block with --bib-only)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEX = HERE / "vs4.tex"
BIB = HERE / "refs.bib"

PREAMBLE = r"""\documentclass[11pt]{article}

\usepackage[a4paper,margin=1in]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,bm}
\usepackage{booktabs}
\usepackage{array}
\usepackage{tabularx}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{microtype}
\usepackage{cite}
\usepackage[hidelinks]{hyperref}
\usepackage{authblk}
\usepackage{flafter}
\usepackage{float}
\usepackage[section]{placeins}
\usepackage[font=small,labelfont=bf]{caption}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\cfoot{\thepage}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
\fancypagestyle{plain}{
  \fancyhf{}
  \cfoot{\thepage}
  \renewcommand{\headrulewidth}{0pt}
  \renewcommand{\footrulewidth}{0pt}
}

\graphicspath{{../figures/}}
\hypersetup{
  pdftitle={Energy-Aware Space-Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors},
  pdfauthor={Chung Truong Thanh, Thanh Bui Tien},
  hypertexnames=false
}
\setlength{\emergencystretch}{3em}
\renewcommand{\topfraction}{0.85}
\renewcommand{\bottomfraction}{0.80}
\renewcommand{\textfraction}{0.10}
\renewcommand{\floatpagefraction}{0.80}

\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\newcommand{\rcs}{r_{\mathrm{cs}}}
\newcommand{\Oset}{\mathcal{O}}
\newcommand{\Aset}{\mathcal{A}}
\newcommand{\Sset}{\mathcal{S}}
\newcommand{\Lset}{\mathcal{L}}
\newcommand{\tr}{\operatorname{tr}}
\newcommand{\hd}[1]{\begin{tabular}[b]{@{}c@{}}#1\end{tabular}}

\title{Energy-Aware Space--Time Sampling Schedules for Virtual Sensing with Failed and Battery-Limited Wireless Sensors}
\author[1,2]{Chung Truong Thanh\thanks{Corresponding author: \texttt{chungtt@ntu.edu.vn}}}
\author[1]{Thanh Bui Tien}
\affil[1]{University of Transport and Communications, No.\ 3 Cau Giay Street, Hanoi, Vietnam}
\affil[2]{Nha Trang University, 02 Nguyen Dinh Chieu, Khanh Hoa, Vietnam}
\date{}
"""

TOC = r"""
\bigskip
\hrule
\vspace{0.5em}
\setcounter{tocdepth}{2}
\begingroup
\small
\setlength{\parskip}{0pt}
\tableofcontents
\endgroup
\vspace{0.5em}
\hrule
\bigskip
"""

END_MATTER = r"""\section*{Acknowledgements}

The Hardanger Bridge monitoring data were collected and released by the Norwegian University of Science and
Technology (NTNU) \cite{Fenerci2021}, and the Hell Bridge Test Arena benchmark data were likewise made publicly
available by NTNU \cite{Svendsen2025}. The authors gratefully acknowledge the teams who designed, operated and
documented both monitoring campaigns.

\section*{Data and code availability}

The Hardanger Bridge and Hell Bridge Test Arena data sets are publicly available as described in
\cite{Fenerci2021} and \cite{Svendsen2025}. The analysis code, including the schedule-design algorithms and the
scripts that generate every figure and table, will be made publicly available upon acceptance of the paper.

"""


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\{(\w+),(.*?)(?=\n@|\Z)", text, flags=re.S):
        typ, key, body = m.group(1).lower(), m.group(2), m.group(3)
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", body):
            fields[f.group(1).lower()] = f.group(2).strip()
        entries[key] = (typ, fields)
    return entries


def fmt_name(n):
    n = n.strip()
    if "," not in n:
        return n.strip("{}")
    last, first = [x.strip() for x in n.split(",", 1)]
    last = last[1:-1] if last.startswith("{") and last.endswith("}") and last.count("{") == 1 else last
    first = re.sub(r"\.\s+", ".~", first)
    return f"{first}~{last}" if first else last


def fmt_authors(a):
    names = [fmt_name(x) for x in re.split(r"\s+and\s+", a)]
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def strip_case_braces(t):
    return re.sub(r"\{([A-Za-z][A-Za-z]*)\}", r"\1", t)


def fmt_entry(typ, f):
    au = fmt_authors(f["author"]) if "author" in f else f.get("organization", "").strip("{}")
    title = strip_case_braces(f.get("title", ""))
    pages = f.get("pages", "")
    year = f.get("year", "")
    doi = ",\ndoi:" + f["doi"].replace("_", r"\_") if "doi" in f else ""
    if typ == "article":
        vol = f.get("volume", "")
        num = f"({f['number']})" if "number" in f else ""
        parts = [p for p in [f"{vol}{num}", pages] if p]
        note = f", {f['note']}" if "note" in f else ""
        return f"{au},\n``{title},''\n\\emph{{{f['journal']}}}, {', '.join(parts + [year]) if parts else year}{note}{doi}."
    if typ == "inproceedings":
        pp = f", pp.~{pages}" if pages else ""
        return f"{au},\n``{title},''\nin \\emph{{{f['booktitle']}}}{pp}, {year}{doi}."
    if typ == "techreport":
        return f"{au},\n\\emph{{{title}}},\n{f.get('type', 'Report')} {f.get('number', '')}, {f['institution']}, {year}."
    if typ == "unpublished":
        return f"{au},\n``{title},''\n{f.get('note', '').lower()}, {year}."
    return f"{au},\n\\emph{{{title}}}, {f.get('note', '')}, {year}."


def bibliography(tex, entries):
    order = []
    for m in re.finditer(r"\\cite\{([^}]*)\}", tex):
        for k in m.group(1).split(","):
            k = k.strip()
            if k and k not in order:
                order.append(k)
    missing = [k for k in order if k not in entries]
    assert not missing, missing
    items = "\n\n".join(f"\\bibitem{{{k}}}\n{fmt_entry(*entries[k])}" for k in order)
    return f"\\begin{{thebibliography}}{{99}}\n\n{items}\n\n\\end{{thebibliography}}\n", len(order)


def convert(s):
    body = s[s.index(r"\begin{document}"):]
    # front matter
    body = body.replace("\\maketitle\n\\onehalfspacing\n\\linenumbers\n", "\\maketitle\n")
    kw = re.search(r"\n\\medskip\\noindent\\textbf\{Keywords:\}(.*?)\n", body).group(1).strip()
    body = re.sub(r"\n\\medskip\\noindent\\textbf\{Keywords:\}.*?\n", "\n", body)
    body = body.replace("\\end{abstract}\n", "\\end{abstract}\n\n\\noindent\\textbf{Keywords:} " + kw + "\n" + TOC, 1)
    body = body.replace("\\begin{abstract}\n\\noindent\n", "\\begin{abstract}\n")
    # author-text citations -> numeric
    body = body.replace(r"\citet{Bao2011} also observed", r"Bao et al.~\cite{Bao2011} also observed")
    body = body.replace(r"\citet{Kullaa2010,Kullaa2013} estimated", r"Kullaa~\cite{Kullaa2010,Kullaa2013} estimated")
    body = body.replace(r"\citet{Kullaa2010} reconstructed", r"Kullaa~\cite{Kullaa2010} reconstructed")
    body = body.replace(r"\citet{", r"\cite{").replace(r"\citep{", r"\cite{")
    assert "\\citet" not in body and "\\citep" not in body
    # data-set citations
    body = body.replace("are learned from 307 healthy records of 30~min (low wind, storms Tor and Roar, and a routine measurement campaign).",
                        "are learned from 307 healthy records of 30~min (low wind, storms Tor and Roar, and a routine measurement campaign) from the public monitoring data set of the bridge \\cite{Fenerci2021}.")
    body = body.replace("It carries 58 vertical accelerometer channels on the deck and the side walls,",
                        "It carries 58 vertical accelerometer channels on the deck and the side walls, from the public benchmark data set of the bridge \\cite{Svendsen2025},")
    # bibliography block + end matter
    body = re.sub(r"\\bibliographystyle\{plainnat\}\n\\bibliography\{refs\}\n", "@@BIB@@\n", body)
    body = body.replace("\\appendix\n", END_MATTER + "\\appendix\n", 1) if "\\appendix" in body else body
    return PREAMBLE + "\n" + body


def main():
    s = TEX.read_text(encoding="utf-8")
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    if "--bib-only" not in sys.argv:
        s = convert(s)
    else:
        s = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}\n", "@@BIB@@\n", s, flags=re.S)
    bib, n = bibliography(s, entries)
    s = s.replace("@@BIB@@\n", bib)
    TEX.write_text(s, encoding="utf-8")
    print(f"ok: {n} references")


if __name__ == "__main__":
    main()
