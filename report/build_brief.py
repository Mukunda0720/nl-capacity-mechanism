"""Build the three-page brief: figures, then report/brief.md -> brief.tex (Pandoc) -> brief.pdf (XeLaTeX).

Run: python report/build_brief.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pypandoc

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_figures  # noqa: E402
from build import xelatex  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    brief_figures.main()
    tex = HERE / "brief.tex"
    pypandoc.convert_file(str(HERE / "brief.md"), "latex", format="markdown+autolink_bare_uris", outputfile=str(tex),
                          extra_args=["--standalone"])
    for _ in range(2):
        r = subprocess.run([xelatex(), "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=HERE,
                           capture_output=True, text=True, errors="replace")
        if r.returncode != 0:
            print(r.stdout[-4000:])
            sys.exit("xelatex failed, see report/brief.log")
    for ext in (".aux", ".out", ".log"):
        (HERE / f"brief{ext}").unlink(missing_ok=True)
    print("wrote", HERE / "brief.pdf")


if __name__ == "__main__":
    main()
