"""Adapt vs4.tex to the Journal of Civil Structural Health Monitoring (Springer) submission guidelines (04/10/2026):
abstract <= 250 words; 'Fig.' caption labels without a final full stop; unpublished companion work cited in the text
only (not in the reference list); acknowledgements moved to the title page; a 'Statements and Declarations' section
before the references; reference list in Springer basic style with full DOI links, in citation order.
Usage: python to_jcshm.py            (one-off conversion, then regenerates the reference list)
       python to_jcshm.py --bib-only (regenerate the reference list from refs.bib after citations change)"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEX = HERE / "vs4.tex"
sys.path.insert(0, str(HERE))
from to_vs1_style import BIB, parse_bib, strip_case_braces  # noqa: E402

ABSTRACT = r"""Wireless sensors on bridges fail, and the nodes that survive must sleep for most of the time to conserve battery. The signals at the failed locations must then be reconstructed from the scattered samples recorded by the survivors, and the quality of this reconstruction depends on which nodes are awake and when. This paper designs that sampling schedule before deployment. Correlations between sensors are learned once from healthy records; a space--time minimum mean-square-error estimator reconstructs the failed sensors, and because its expected error depends only on which samples are recorded, every candidate schedule can be scored in advance. The schedule is selected greedily to minimise this expected error under an energy budget that counts both recorded samples and wake-ups, with the wake-up cost derived from hardware data sheets. On a suspension bridge under wind and a truss bridge under shaker excitation, including damaged states, the designed schedules outperform synchronised and staggered duty cycles of equal energy in every case tested, reducing the reconstruction error by a factor of 1.6--2.9 at realistic wake-up costs; the advantage grows as waking becomes more expensive and persists against a concentration rule tuned on the test data. The expected-error index ranks schedules almost perfectly, so that the choice can be made before deployment, and the designed schedules degrade gracefully when further sensors fail. The results yield simple operating rules for duty-cycled monitoring networks.
"""

DECLARATIONS = r"""\section*{Statements and Declarations}

\paragraph{Funding} The authors did not receive support from any organization for the submitted work.
% TODO (authors): confirm; if there is a grant, state funder and grant number here and in the submission system.

\paragraph{Competing interests} The authors have no competing interests to declare that are relevant to the content of this article.

\paragraph{Author contributions} Chung Truong Thanh: conceptualization, methodology, software, formal analysis, investigation, visualization, writing -- original draft. Thanh Bui Tien: supervision, validation, writing -- review and editing. All authors read and approved the final manuscript.
% TODO (authors): confirm the CRediT roles above.

\paragraph{Data availability} The Hardanger Bridge monitoring data \cite{Fenerci2021} and the Hell Bridge Test Arena benchmark data \cite{Svendsen2025} analysed in this study are publicly available from the sources given in those references.

\paragraph{Code availability} The code that implements the schedule design and generates every figure and table is available from the corresponding author on reasonable request and will be released publicly upon acceptance.

% TODO (authors): Springer policy -- use of large language models beyond AI-assisted copy editing must be documented
% in the Methods section. Decide and add the appropriate statement before submission (see README in submission_JCSHM).

"""


def sp_name(n):
    n = n.strip()
    if "," not in n:
        return n.strip("{}")
    last, first = [x.strip() for x in n.split(",", 1)]
    if last.startswith("{") and last.endswith("}"):
        last = last[1:-1]
    suffix = ""
    if last.endswith(" Jr."):
        last, suffix = last[:-4], " Jr"
    initials = "".join(re.findall(r"(\{\\[A-Za-z]\}|[A-Z])[a-z]*\.?", first.replace("-", " ")))
    return f"{last} {initials}{suffix}".strip()


def sp_entry(typ, f):
    au = ", ".join(sp_name(x) for x in re.split(r"\s+and\s+", f["author"])) if "author" in f else f.get("organization", "").strip("{}")
    title = strip_case_braces(f.get("title", "")).rstrip(".")
    year = f.get("year", "")
    doi = (" \\url{https://doi.org/" + f["doi"] + "}") if "doi" in f else ""
    if typ == "article":
        vol = f.get("volume", "")
        num = f"({f['number']})" if "number" in f else ""
        pages = f":{f['pages']}" if "pages" in f else ""
        note = f". {f['note']}" if "note" in f else ""
        src = f"{f['journal']} {vol}{num}{pages}".strip()
        return f"{au} ({year}) {title}. {src}{note}.{doi}"
    if typ == "inproceedings":
        pp = f", pp {f['pages']}" if "pages" in f else ""
        return f"{au} ({year}) {title}. In: {f['booktitle']}{pp}.{doi}"
    if typ == "book":
        return f"{au} ({year}) {title}. {f['publisher']}, {f['address']}."
    if typ == "techreport":
        return f"{au} ({year}) {title}. {f.get('type', 'Report')} {f.get('number', '')}, {f['institution']}."
    return f"{au} ({year}) {title}. {f.get('note', '')}."


def bibliography(tex, entries):
    order = []
    for m in re.finditer(r"\\cite\{([^}]*)\}", tex):
        for k in m.group(1).split(","):
            k = k.strip()
            if k and k not in order:
                order.append(k)
    missing = [k for k in order if k not in entries]
    assert not missing, missing
    items = "\n\n".join(f"\\bibitem{{{k}}}\n{sp_entry(*entries[k])}" for k in order)
    return f"\\begin{{thebibliography}}{{99}}\n\n{items}\n\n\\end{{thebibliography}}\n", len(order)


def convert(s):
    a, b = s.index("\\begin{abstract}\n") + len("\\begin{abstract}\n"), s.index("\\end{abstract}")
    s = s[:a] + ABSTRACT + s[b:]
    s = s.replace("\\usepackage[font=small,labelfont=bf]{caption}",
                  "\\usepackage[font=small,labelfont=bf]{caption}\n\\captionsetup[figure]{name=Fig.,labelsep=space}")
    # figure captions: no full stop at the end
    def fix(m):
        body = m.group(0)
        return re.sub(r"\.\}(\s*\n\s*\\label\{fig:)", r"}\1", body)
    s = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", fix, s, flags=re.S)
    # unpublished companion: text only
    s = s.replace("stopped recording at the same time \\cite{Companion}.", "stopped recording at the same time \\cite{Fenerci2021}.")
    s = s.replace("A companion study treats the spatial problem alone, namely the reconstruction of lost sensors from survivors that record continuously and an a priori index of its error \\cite{Companion}.",
                  "A companion study by the authors, currently in preparation, treats the spatial problem alone, namely the reconstruction of lost sensors from survivors that record continuously and an a priori index of its error.")
    assert "\\cite{Companion}" not in s, "companion citation left"
    # end matter
    i = s.index("\\section*{Acknowledgements}"); j = s.index("\\appendix")
    s = s[:i] + DECLARATIONS + s[j:]
    return s


def main():
    s = TEX.read_text(encoding="utf-8")
    if "--bib-only" not in sys.argv:
        s = convert(s)
    s = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}\n", "@@BIB@@\n", s, flags=re.S)
    bib, n = bibliography(s, parse_bib(BIB.read_text(encoding="utf-8")))
    s = s.replace("@@BIB@@\n", bib)
    TEX.write_text(s, encoding="utf-8")
    a = s[s.index("\\begin{abstract}") + 16:s.index("\\end{abstract}")]
    print(f"ok: {n} references; abstract {len(a.split())} words")


if __name__ == "__main__":
    main()
