#!/usr/bin/env python3
"""Check both engines/languages, numbering and unique hyperlink anchors."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
expected = {"thm:a": "1.1", "prop:a": "1.2", "late:a": "1.3",
            "thm:b": "2.1", "prop:b": "2.2"}

def main():
    subprocess.run(["l3build", "unpack", "-q"], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory(prefix="fduthesis-theorem-") as d:
        for engine in ("xelatex", "lualatex"):
            for cls in ("fduthesis", "fduthesis-en"):
                name = f"{engine}-{cls}"
                work = Path(d) / name
                work.mkdir()
                for pattern in ("*.cls", "*.def", "*.sty"):
                    for path in (ROOT / "build" / "unpacked").glob(pattern):
                        shutil.copy2(path, work / path.name)
                shutil.copy2(ROOT / "test" / "theorem-2026.tex", work)
                (work / "main.tex").write_text(
                    fr"\def\ThesisClass{{{cls}}}\input{{theorem-2026.tex}}" + "\n",
                    encoding="utf-8")
                for n in range(2):
                    result = subprocess.run(
                        [engine, "-halt-on-error", "-interaction=nonstopmode", "main.tex"],
                        cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        text=True, encoding="utf-8", errors="replace"
                    )
                    if result.returncode:
                        raise RuntimeError(name + "\n" + result.stdout[-5000:])
                aux = (work / "main.aux").read_text(encoding="utf-8")
                labels = dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]+)", aux))
                assert all(labels.get(k) == v for k, v in expected.items()), (name, labels)
                anchors = re.findall(r"\\newlabel\{(?:thm:|prop:|late:)[^}]+\}\{\{[^}]*\}\{[^}]*\}\{[^}]*\}\{([^}]*)", aux)
                assert len(anchors) == len(expected) and len(set(anchors)) == len(anchors), (name, anchors)
                assert "undefined references" not in result.stdout and "destination with the same identifier" not in result.stdout
                assert (work / "main.pdf").is_file()
                print("PASS", name, flush=True)

if __name__ == "__main__":
    main()
