"""times.py IMAGE... (base first): seconds of the better of two runs. lets: n lets in a row, stopped after the entry. first-in: n names, then read in the order made, W too small to go on after them."""
import sys, time, subprocess, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]; import draw
sys.setrecursionlimit(10**6)
def doc(n, kind, live):
    s = {}
    for i in range(n): s["i%d" % i] = ["tuple", []]; s["l%d" % i] = ["let", "i%d" % i, "l%d" % (i + 1)]
    if kind == "lets": s["l%d" % n] = ["local", "main.l0"]
    else: s["l%d" % n] = ["tuple", ["r%d" % i for i in range(n)]]; s.update({"r%d" % i: ["local", "main.l%d" % i] for i in range(n)})
    g = {"W": 1 if kind == "lets" else 2 * n + 1, "C": n + 5, **({"L": 10**9} if live else {})}
    return json.dumps(draw.document(({"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}, [], "e", {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": "l0", "sites": s}}}), g, None, "a4-live" if live else "a3b-pair")).encode()
for kind, ns in (("lets", (2000, 4000)), ("first-in", (300, 600))):
    for im in sys.argv[1:]:
        t = []
        for n in ns:
            b = doc(n, kind, "base" not in im); best = 99
            for _ in range(2): a = time.time(); p = subprocess.run([im, "E3/S", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True); best = min(best, time.time() - a); assert p.returncode == 0, p.stderr
            t.append("%d: %.2f" % (n, best))
        print("%-9s %-34s %s" % (kind, Path(im).parent.name, "  ".join(t)), flush=True)
