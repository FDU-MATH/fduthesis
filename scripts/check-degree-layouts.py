#!/usr/bin/env python3
"""Smoke-test the six degree/language combinations under both TeX engines."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UNPACKED = ROOT / "build" / "unpacked"
FIXTURES = ROOT / "test"

def main():
    subprocess.run(["l3build", "unpack", "-q"], cwd=ROOT, check=True)
    failures = []
    with tempfile.TemporaryDirectory(prefix="fduthesis-layouts-") as temp:
        base = Path(temp)
        for engine in ("xelatex", "lualatex"):
            for degree in ("bachelor", "master", "doctor"):
                for cls in ("fduthesis", "fduthesis-en"):
                    for fixture in ("cover-2026", "abstract-2026"):
                        name = f"{engine}-{degree}-{cls}-{fixture}"
                        work = base / name
                        work.mkdir()
                        for pattern in ("*.cls", "*.def", "*.sty"):
                            for path in UNPACKED.glob(pattern):
                                shutil.copy2(path, work / path.name)
                        shutil.copy2(FIXTURES / (fixture + ".tex"), work)
                        shutil.copy2(ROOT / "testfiles/support/fudan-name.pdf", work)
                        (work / "test.tex").write_text(
                            fr"\def\ThesisType{{{degree}}}"
                            fr"\def\ThesisClass{{{cls}}}"
                            fr"\input{{{fixture}.tex}}" + "\n",
                            encoding="utf-8")
                        result = subprocess.run(
                            [engine, "-halt-on-error", "-interaction=nonstopmode", "test.tex"],
                            cwd=work, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
                        if result.returncode or not (work / "test.pdf").is_file():
                            failures.append(name)
                            print(result.stdout[-4000:])
                            print(f"FAIL {name}", flush=True)
                        else:
                            print(f"PASS {name}", flush=True)
    if failures:
        raise SystemExit("\n".join(failures))

if __name__ == "__main__":
    main()
