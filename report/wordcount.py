"""Word count of the report's main text per chapter (figures, equations, tables and references excluded)."""
import re
from pathlib import Path

s = (Path(__file__).parent / "report.md").read_text(encoding="utf-8")
main = s.split("\n# References", 1)[0]
main = re.sub(r"\\begin\{(figure|equation)\}.*?\\end\{\1\}", "", main, flags=re.S)
main = re.sub(r"^\|.*\|\s*$|^Table: .*$", "", main, flags=re.M)
total = 0
for ch in re.split(r"\n# ", main)[1:]:
    n = len(re.findall(r"[A-Za-z0-9]\S*", ch))
    total += n
    print(f"{n:6d}  {ch.splitlines()[0]}")
print(f"{total:6d}  total main text")
