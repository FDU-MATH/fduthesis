#!/usr/bin/env python3
"""Compile the GB/T 7714-2025 fixture using both engines and both backends."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UNPACKED = ROOT / "build" / "unpacked"
FIXTURES = ROOT / "test"

def run(command, cwd, log_path):
    result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace", check=False)
    with log_path.open("a", encoding="utf-8") as log:
        log.write(result.stdout)
    if result.returncode:
        print(result.stdout[-4000:])
        raise RuntimeError(f"{command[0]} exited {result.returncode}")

def main():
    subprocess.run(["l3build", "unpack", "-q"], cwd=ROOT, check=True)
    failures = []
    with tempfile.TemporaryDirectory(prefix="fduthesis-bibliography-") as temp:
        base = Path(temp)
        for engine in ("xelatex", "lualatex"):
            for backend in ("bibtex", "biblatex"):
                for style in ("numerical", "author-year"):
                    name = f"{engine}-{backend}-{style}"
                    work = base / name
                    work.mkdir()
                    for pattern in ("*.cls", "*.def", "*.sty"):
                        for path in UNPACKED.glob(pattern):
                            shutil.copy2(path, work / path.name)
                    for extension in ("tex", "bib"):
                        shutil.copy2(FIXTURES / f"bibliography-2025.{extension}",
                                     work / f"bibliography-2025.{extension}")
                    (work / "test.tex").write_text(
                        fr"\def\BibliographyBackend{{{backend}}}"
                        fr"\def\BibliographyStyle{{{style}}}"
                        r"\input{bibliography-2025.tex}" + "\n",
                        encoding="utf-8")
                    log = work / "commands.log"
                    tex = [engine, "-halt-on-error", "-interaction=nonstopmode", "test.tex"]
                    try:
                        run(tex, work, log)
                        run(["bibtex" if backend == "bibtex" else "biber", "test"], work, log)
                        run(tex, work, log)
                        run(tex, work, log)
                        output = (work / "test.log").read_text(encoding="utf-8", errors="replace")
                        if "undefined citations" in output.lower():
                            raise RuntimeError("unresolved citations")
                        if backend == "bibtex":
                            suffix = "numeric" if style == "numerical" else "authoryear"
                            actual = (work / "test.blg").read_text(encoding="utf-8", errors="replace")
                            if f"gbt7714-2025-{suffix}.bst" not in actual:
                                raise RuntimeError("incorrect BibTeX style")
                        else:
                            expected = "gb7714-2025.bbx" if style == "numerical" else "gb7714-2025ay.bbx"
                            if expected not in output:
                                raise RuntimeError("incorrect BibLaTeX style")
                        print(f"PASS {name}", flush=True)
                    except (RuntimeError, OSError) as error:
                        failures.append(f"{name}: {error}")
                        print(f"FAIL {failures[-1]}", flush=True)
    if failures:
        raise SystemExit("\n".join(failures))

if __name__ == "__main__":
    main()
