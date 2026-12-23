"""Finite source-transcription checker. Run from a directory holding the nine input paths."""
import re
import pathlib
import sys
p = pathlib.Path(sys.argv[1])
qs = (p / "compiler/m2/editions/E3/QUESTIONS.md").read_text()
keys = [line.split("|")[1].strip() for line in qs.splitlines() if line.startswith("| ")][1:]
assert keys == ["P5", "E2 closing", "Before reference capture", "Reference runs", "Image and cleanup runs"]
assert "No gate above is claimed closed." in qs
print("E01: all five source dependency rows; explicit no-closure sentence")
source = (p / "compiler/m2/editions/E3/BYTE-CASES.md").read_text()
rows = [line.split("|")[1:-1] for line in source.splitlines() if re.match(r"\| Stop\d\d \|", line)]
assert len(rows) == 12
def pair(s):
    return tuple(int(x) for x in re.findall(r"\d+", s))
def add(a,b):
    return tuple(x+y for x,y in zip(a,b))
def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))
expect = [("plain",(4,0)),("ruled",(3,0)),("addition",(27,1)),("tuple",(5,2))]
checks=0
for i,(form,initial) in enumerate(expect):
    g=rows[i*3:i*3+3]
    assert [r[2].strip() for r in g] == ["before-quote","hold","commit"]
    assert all(r[1].strip()==form for r in g)
    baseline,held,paid=g
    totals=[add(pair(r[4]),pair(r[7])) for r in g]
    assert totals==[initial]*3
    assert pair(baseline[5])==pair(paid[5])==(0,0)
    assert pair(baseline[6])==pair(held[6])==(0,0)
    assert pair(held[5])==pair(paid[6])==sub(pair(paid[4]),pair(baseline[4]))
    assert sub(pair(held[7]),pair(held[5]))!=pair(held[7])
    assert add(pair(held[4]),sub(pair(held[7]),pair(held[5])))!=initial
    print(form,initial,"3 conservation checks, selected debit delta and bad hold rejected")
    checks+=3
assert checks==12
print("E02: 12/12 conservation; 4/4 debit deltas; 4/4 altered hold rows rejected")
