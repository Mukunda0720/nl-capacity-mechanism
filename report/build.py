"""Build the study report: figures, then Markdown -> LaTeX (Pandoc) -> PDF (XeLaTeX, run twice for references).

Needs: pip install pypandoc-binary matplotlib, and a TeX distribution with xelatex on the PATH (or in XELATEX).
Run: python report/build.py [--no-figures]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pypandoc

HERE = Path(__file__).resolve().parent


def xelatex() -> str:
    env = os.environ.get("XELATEX")
    if env:
        return env
    found = shutil.which("xelatex")
    if found:
        return found
    miktex = Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64/xelatex.exe"
    if miktex.exists():
        return str(miktex)
    sys.exit("xelatex not found. Install a TeX distribution or set XELATEX.")


def main() -> None:
    if "--no-figures" not in sys.argv:
        subprocess.run([sys.executable, str(HERE / "make_figures.py")], check=True)
    tex = HERE / "report.tex"
    pypandoc.convert_file(str(HERE / "report.md"), "latex", format="markdown+autolink_bare_uris", outputfile=str(tex),
                          extra_args=["--standalone", "--top-level-division=chapter"])
    for _ in range(3):  # contents, lists and cross-references settle after repeated runs
        r = subprocess.run([xelatex(), "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=HERE,
                           capture_output=True, text=True, errors="replace")
        if r.returncode != 0:
            print(r.stdout[-4000:])
            sys.exit("xelatex failed, see report/report.log")
    for ext in (".aux", ".toc", ".lof", ".lot", ".out"):
        (HERE / f"report{ext}").unlink(missing_ok=True)
    print("wrote", HERE / "report.pdf")


if __name__ == "__main__":
    main()
