#!/usr/bin/env python3
"""Check optional Chinese ASCII punctuation and unchanged native scopes."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BODY = r"""
\newsavebox\pbox
\newcommand\measurepunct[2]{\sbox\pbox{#2}\typeout{PUNCT-#1=\the\wd\pbox}}
\begin{document}
\chapter{Test}\label{test}
\measurepunct{plain}{甲乙}
\measurepunct{comma}{甲,乙}
\measurepunct{comma-space}{甲, 乙}
\measurepunct{period}{甲.乙}
\measurepunct{period-space}{甲. 乙}
\measurepunct{colon}{甲:乙}
\measurepunct{colon-space}{甲: 乙}
\measurepunct{semicolon}{甲;乙}
\measurepunct{semicolon-space}{甲; 乙}
\measurepunct{decimal}{1.25}
\measurepunct{abbr}{\fduabbr{e.g.}}
\measurepunct{math}{甲,$a+b$}
\measurepunct{math-space}{甲, $a+b$}
\measurepunct{reference}{甲,\ref{test}}
\measurepunct{reference-space}{甲, \ref{test}}
\begin{abstract-en}
\measurepunct{abstract}{A. B}
\end{abstract-en}
\begin{thebibliography}{1}
\bibitem{item}\measurepunct{bib}{A. B} A. B.
\end{thebibliography}
\measurepunct{after-bib}{甲,乙}
\end{document}
"""

def main():
    subprocess.run(["l3build", "unpack", "-q"], cwd=ROOT, check=True)
    cases = (
        ("xelatex", "fduthesis", None),
        ("xelatex", "fduthesis", "true"),
        ("xelatex", "fduthesis", "false"),
        ("lualatex", "fduthesis", None),
        ("lualatex", "fduthesis", "true"),
        ("xelatex", "fduthesis-en", "true"),
    )
    widths = {}
    with tempfile.TemporaryDirectory(prefix="fduthesis-punctuation-") as temp:
        for engine, cls, setting in cases:
            work = Path(temp) / f"{engine}-{cls}-{setting}"
            work.mkdir()
            for pattern in ("*.cls", "*.def", "*.sty"):
                for path in (ROOT / "build" / "unpacked").glob(pattern):
                    shutil.copy2(path, work / path.name)
            option = "" if setting is None else f",ascii-punctuation-spacing={setting}"
            text = (fr"\documentclass[type=master]{{{cls}}}" + "\n"
                    + fr"\fdusetup{{style={{auto-make-cover=false{option}}},info={{title=Test,title*=Test}}}}" + "\n"
                    + BODY)
            (work / "test.tex").write_text(text, encoding="utf-8")
            for _ in range(2):
                run = subprocess.run([engine, "-halt-on-error", "-interaction=nonstopmode", "test.tex"],
                                     cwd=work, capture_output=True, text=True, errors="replace")
                if run.returncode:
                    raise RuntimeError(work.name + "\n" + run.stdout[-4000:])
            data = dict((key, float(value)) for key, value in re.findall(r"^PUNCT-([a-z-]+)=([0-9.]+)pt$", run.stdout, re.M))
            assert len(data) == 18, (work.name, data)
            widths[(engine, cls, setting)] = data
            if setting == "true" and (engine != "xelatex" or cls != "fduthesis"):
                assert "ASCII punctuation spacing requires the Chinese" in run.stdout
            print("PASS", work.name, flush=True)
        default = widths["xelatex", "fduthesis", None]
        enabled = widths["xelatex", "fduthesis", "true"]
        for name in ("comma", "period", "colon", "semicolon"):
            assert abs(enabled[name] - 1.5*enabled["plain"]) < 0.02, (name, enabled)
            assert abs(enabled[name] - enabled[name+"-space"]) < 0.02, (name, enabled)
        for name in ("decimal", "abbr", "abstract", "bib"):
            assert abs(enabled[name] - default[name]) < 0.02, (name, enabled, default)
        for name in ("math", "reference"):
            assert abs(enabled[name] - enabled[name+"-space"]) < 0.02, (name, enabled)
        assert abs(enabled["after-bib"] - enabled["comma"]) < 0.02
        assert default == widths["xelatex", "fduthesis", "false"]
        assert widths["lualatex", "fduthesis", None] == widths["lualatex", "fduthesis", "true"]


if __name__ == "__main__":
    main()
