"""Set Markdown pipe-table column widths in report.md in proportion to their content (Pandoc reads the dashes)."""
import re
from pathlib import Path

p = Path(__file__).parent / "report.md"
lines = p.read_text(encoding="utf-8").split("\n")
out, i = [], 0
while i < len(lines):
    if lines[i].startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", lines[i + 1]):
        j = i + 2
        while j < len(lines) and lines[j].startswith("|"):
            j += 1
        rows = [[c.strip() for c in lines[k].strip("|").split("|")] for k in [i] + list(range(i + 2, j))]
        n = len(rows[0])
        w = [max(min(len(r[c]) if c < len(r) else 0, 60) for r in rows) for c in range(n)]
        lw = [max((len(t) for r in rows if c < len(r) for t in r[c].replace("`", "").split()), default=0) for c in range(n)]
        w = [max(x, 13, round(1.5 * l) + 3) for x, l in zip(w, lw)]
        tot = sum(w)
        dashes = [max(3, round(100 * x / tot)) for x in w]
        out += [lines[i], "|" + "|".join("-" * d for d in dashes) + "|"] + lines[i + 2:j]
        i = j
    else:
        out.append(lines[i])
        i += 1
p.write_text("\n".join(out), encoding="utf-8")
