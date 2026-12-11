#!/usr/bin/env python3
"""Verify degree-sensitive font defaults and local contents-link colours."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    subprocess.run(["l3build", "unpack", "-q"], cwd=ROOT, check=True)
    cases = (
        ("bachelor", "", "xits", "fdu@link"),
        ("master", "", "auto", "black"),
        ("doctor", "font=times,toc-link-color=inherit", "xits", "fdu@link"),
        ("bachelor", "toc-link-color=black", "xits", "black"),
    )
    with tempfile.TemporaryDirectory(prefix="fduthesis-font-toc-") as temp:
        base = Path(temp)
        for engine in ("xelatex", "lualatex"):
            for cls in ("fduthesis", "fduthesis-en"):
                for index, (degree, settings, font, color) in enumerate(cases):
                    name = f"{engine}-{cls}-{index}"
                    work = base / name
                    work.mkdir()
                    for pattern in ("*.cls", "*.def", "*.sty"):
                        for path in (ROOT / "build" / "unpacked").glob(pattern):
                            shutil.copy2(path, work / path.name)
                    (work / "test.tex").write_text(
                        fr"\documentclass[type={degree}]{{{cls}}}" + "\n" +
                        fr"\fdusetup{{style={{auto-make-cover=false,{settings}}}}}" + "\n" + r"""
\makeatletter
\begin{document}
\IfFontExistsTF{Times New Roman}{\typeout{FONTEXISTS=yes}}{\typeout{FONTEXISTS=no}}
\typeout{FONT=\fontname\font}
\typeout{BEFORE=\@linkcolor}
\addtocontents{toc}{\protect\typeout{INSIDE=\protect\@linkcolor}}
\addtocontents{lof}{\protect\typeout{INSIDEFIG=\protect\@linkcolor}}
\addtocontents{lot}{\protect\typeout{INSIDETAB=\protect\@linkcolor}}
\tableofcontents
\listoffigures
\listoftables
\typeout{AFTER=\@linkcolor}
\chapter{Test}\label{foo}\ref{foo}
\end{document}
""", encoding="utf-8")
                    for _ in range(2):
                        result = subprocess.run([engine, "-halt-on-error", "-interaction=nonstopmode", "test.tex"], cwd=work, capture_output=True, text=True, errors="replace")
                        if result.returncode:
                            raise RuntimeError(name + "\n" + result.stdout[-5000:])
                    output = result.stdout
                    font_name = re.search(r"^FONT=(.*)$", output, re.M).group(1)
                    normalized = re.sub(r"[^a-z]", "", font_name.lower())
                    expected = "timesnewroman" if font == "auto" and "FONTEXISTS=yes" in output else "xits"
                    assert expected in normalized, (name, expected, font_name)
                    for marker, value in (("BEFORE", "fdu@link"), ("INSIDE", color), ("INSIDEFIG", color), ("INSIDETAB", color), ("AFTER", "fdu@link")):
                        assert f"{marker}={value}\n" in output, (name, marker, value)
                    print(f"PASS {name}", flush=True)


if __name__ == "__main__":
    main()
