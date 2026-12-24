"""The three changed texts of checks/check.py --faults, compiled and run: what do their images write? And 0619's reads-by-pattern isn't asked here."""
from image import *
from three import three
import re
source = (TREE / "reference/lean/E3-text/checks/check.py").read_text()
line = lambda i: f"if(!a1_step(r,&f,{i})) goto stop;\n"
rows = {n: (o, w) for n, o, w in [
  ("a macro on top", '#include "a1.h"\n', '#include "a1.h"\n#define a1_move(r,f,i) (a1_release(r,f,7,true) && a1_step(r,f,1) && (a1_move)(r,f,1))\n'),
  ("row a has the place of b", '{"a","main.a"', '{"a","main.b"'),
  ("the first two reads exchanged", line(1) + line(2), line(2) + line(1))]}
s = three["nested"]; right = evaluator(s)
for name, edits in {"nothing": [], **{n: [e] for n, e in rows.items()}}.items():
    code, out, why = image(s, edits, name)["ordinary"]
    ls = [json.loads(l) for l in out.splitlines()]
    print(f"{name}: exit {code}, {'the same record' if (code, out) == right['ordinary'][:2] else 'ANOTHER RECORD'}:",
          [l.get("site", "") for l in ls[:-1]], ls[-1].get("projection", {}).get("result"))
