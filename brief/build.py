"""Build the policy brief: figures, then brief.md -> brief.tex (Pandoc) -> brief.pdf (XeLaTeX).

Run: python brief/build.py [--no-figures]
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
    found = os.environ.get("XELATEX") or shutil.which("xelatex")
    miktex = Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64/xelatex.exe"
    if found:
        return found
    if miktex.exists():
        return str(miktex)
    sys.exit("xelatex not found. Install a TeX distribution or set XELATEX.")


def main() -> None:
    if "--no-figures" not in sys.argv:
        subprocess.run([sys.executable, str(HERE / "figures.py")], check=True)
    tex = HERE / "brief.tex"
    pypandoc.convert_file(str(HERE / "brief.md"), "latex", format="markdown+autolink_bare_uris", outputfile=str(tex),
                          extra_args=["--standalone"])
    for _ in range(2):
        r = subprocess.run([xelatex(), "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=HERE,
                           capture_output=True, text=True, errors="replace")
        if r.returncode != 0:
            print(r.stdout[-4000:])
            sys.exit("xelatex failed, see brief/brief.log")
    for ext in (".aux", ".out", ".log", ".tex"):
        (HERE / f"brief{ext}").unlink(missing_ok=True)
    print("wrote", HERE / "brief.pdf")


if __name__ == "__main__":
    main()
