"""The words of the other pages: python3 words.py TREE 23|24 (24 may come with or without 23)"""
import sys
from pathlib import Path
root, w = Path(sys.argv[1]), sys.argv[2]; p = root / "examples/README.md"; s = p.read_text()
def once(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
both = "23-refutation" in s
row = " · [21](21-colours/README.md) k colours are enough for a map, and fewer are not"
if w == "23":
    once(row, row + " · [23](23-refutation/README.md) conditions can't all be satisfied"); once("15 to 22 are written for edition 4", "15 to 23 are written for edition 4")
    once("Programs 16 and 21 check a certificate too: their yes is `1`.", "Programs 16, 21 and 23 check a certificate too: their yes is `1`.")
    q = root / "examples/21-colours/README.md"; t = q.read_text(); a = "A search through all colourings would settle it, but this program makes none."; assert t.count(a) == 1
    q.write_text(t.replace(a, a + " [Program 23](../23-refutation/README.md) checks evidence of another kind that three colours aren't enough here."))
else:
    tail = " · [23](23-refutation/README.md) conditions can't all be satisfied" if both else ""
    once(row + tail, row + tail + " · [24](24-never-negative/README.md) a polynomial is never negative"); once(f"15 to {23 if both else 22} are written for edition 4", "15 to 24 are written for edition 4")
    once("Programs 16, 21 and 23 check a" if both else "Programs 16 and 21 check a", "Programs 16, 21, 23 and 24 check a" if both else "Programs 16, 21 and 24 check a")
p.write_text(s)
