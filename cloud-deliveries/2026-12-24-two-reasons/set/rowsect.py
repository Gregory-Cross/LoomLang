"""The sections of the 82 `row-*` documents as last-lines-four has them (its checks/mend.py): add.py writes the old ones."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "compiler/m2/editions/E4/tests/SET.tsv"; out = []; n = 0
for l in p.read_bytes().decode().split("\n"):
    r = l.split("\t")
    if r[0].startswith("row-"): assert r[4] == "E4-b, Table E4-b, prices"; r[4] = "E4-e, Interruptions" if r[0].rsplit("-", 1)[1] in ("before", "hold", "commit") else "E3-b, Charges and timing"; n += 1
    out.append("\t".join(r))
assert n == 82; p.write_bytes("\n".join(out).encode())
