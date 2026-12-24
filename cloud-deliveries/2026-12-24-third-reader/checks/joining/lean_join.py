"""In a clone T that stands at series 16 of last-reader, with the 3-way result of 13-proofs-21-22: settle the clashes."""
import re, sys
from pathlib import Path
L = None
C = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
def settle(name, rule):
    f = L/name; t = f.read_text(encoding="utf-8"); n = len(C.findall(t)); k = iter(range(n)); t = C.sub(lambda m: rule(next(k), m[1], m[2]), t)
    assert "<<<<" not in t and ">>>>" not in t; f.write_text(t, encoding="utf-8"); return n
def one(t, *pairs):
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
def audit(i, o, h):
    return o + "end\n\n" + h if "/-! 20." in o else o + h
def check(i, o, h):
    if "20-ramsey-graph" in o and "edition 4 only" in o: return one(o, ('("lt", "s1")}     # edition 4 only\n', '("lt", "s1"),\n')) + h
    return o + h
def readme(i, o, h):
    if o.startswith("[The shelf]"): return one(o, ("thirteen programs", "fifteen programs"), ("and eight written", "and ten written"), ("Of the eight,", "Of the ten,"))
    if o.startswith("Five are written"): return "Seven are written for edition 4 alone:\n"
    if "From a program to its theorem" in o:
        o = one(o, ("one of these five programs", "one of these seven programs"), ("`data/20-ramsey-graph.json`\n", "`data/20-ramsey-graph.json`\n" + "".join(l + "\n" for l in h.split("\n") if l.startswith("- 2"))))
        return o + "| 21 | `coloursRun`, `returns` | [Shelf4/Colours/Proved.lean](Shelf4/Colours/Proved.lean) |\n| 22 | `circuitsRun`, `yes_iff` | [Shelf4/Circuits/Answered.lean](Shelf4/Circuits/Answered.lean) |\n"
    if "**Program 20.**" in o: return o + "\n" + h
    if "What an answer other" in o: return h.split("\n")[0] + "\n" + one(o.split("\n")[1], ("how dear 18, 19 and 20 are", "how dear 18 to 22 are")) + "\n"
    if "`Shelf4/Graph`" in o: return o + h
    if "--faults" in o: return one(o, ("sixty-seven faults in copies, and six more", "seventy-five faults in copies, and eight more"), ("16 to 20 of the shelf", "16 to 22 of the shelf"))
    raise SystemExit(o[:200])
def main(w):
    global L; L = Path(w)/"reference/lean/E4-shelf"
    settle("README.md", readme); settle("checks/Audit.lean", audit); settle("checks/check.py", check)
