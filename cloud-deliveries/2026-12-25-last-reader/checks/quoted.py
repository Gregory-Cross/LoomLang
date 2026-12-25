#!/usr/bin/env python3
"""quoted.py TREE    Does every quotation in E4/QUESTIONS.md stand in one of its sources? Capitals and a closing full stop aside. Exit 1 if one doesn't."""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]); E = T / "compiler/m2/editions"
src = "".join(p.read_text(encoding="utf-8") for p in (E / "E4/EDITION.md", E / "E4/MEMBERS.md", E / "E3/EDITION.md", E / "E2/EDITION.md", E / "E3/descriptor.json", T / "compiler/m2/development/stream_compare.py")).lower()
q = re.findall(r'"([^"]{6,})"', (E / "E4/QUESTIONS.md").read_text(encoding="utf-8"))
bad = [x for x in q if x.rstrip(".").replace("[A]", "a").lower() not in src]
print(len(q), "quotations, not found:", bad); sys.exit(bool(bad) or not q)
