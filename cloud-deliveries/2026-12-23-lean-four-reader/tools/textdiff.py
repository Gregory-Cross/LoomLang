#!/usr/bin/env python3
"""textdiff.py WHOLE REVIEWED: compare each file of the written-out E4 with the reviewed text (reference/lean/E3 after five patches),
library name aside. Three levels: lines without blank ones; then, if they differ, code only (comments dropped, white space joined)."""
import difflib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from expand import blank
A, B = Path(sys.argv[1]), Path(sys.argv[2])
norm = lambda t: [l.rstrip() for l in t.replace("LoomE4", "LoomE3").split("\n") if l.strip()]
code = lambda t: " ".join(blank("\n".join(l for l in norm(t) if not l.startswith("import ")), strings=False).split())
rel = lambda R, l: {p.relative_to(R / l).as_posix(): p for p in (R / l).rglob("*.lean")}
a, b = rel(A, "LoomE4"), rel(B, "LoomE3"); same = 0
print("only in E4:", sorted(a.keys() - b.keys())); print("only in the reviewed text:", sorted(b.keys() - a.keys()))
for f in sorted(a.keys() & b.keys()):
    x, y = norm(a[f].read_text()), norm(b[f].read_text())
    if x == y: same += 1; continue
    print(f"{f}: {'comments or imports only' if code(chr(10).join(x)) == code(chr(10).join(y)) else 'CODE DIFFERS'}")
    if "-v" in sys.argv: print("\n".join("   " + l for l in difflib.unified_diff(y, x, "reviewed", "E4", lineterm="", n=0)))
print(f"{same} of {len(a.keys() & b.keys())} files equal")
