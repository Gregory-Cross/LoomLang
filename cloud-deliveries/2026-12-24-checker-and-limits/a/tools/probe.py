"""python3 probe.py START.json TEXT.c [CHECKER.py] : the checker's word, the evaluator's record and the compiled image's record, for both observers.
A text without the prefix of #defines gets the one of a1_bundle.py. Environment as in lab.py. The last line is the verdict:
FINE | HOLE (a yes, but another record than the evaluator's, or the image prints another one, or doesn't compile) | NO (the checker refuses)."""
import importlib.util, json, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "tools")]
import lab, a1_emit

def load(path):
    s = importlib.util.spec_from_file_location("checker_" + str(abs(hash(str(path)))), path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def image(data, c):
    old = lab.units
    if c.startswith(b"#define"):
        lab.units = lambda d, mode="production": (b"", old(d, mode)[1])
    try: return lab.build(data, c)
    finally: lab.units = old

def probe(checker, data, c, compile=True):
    """(verdict, [details])"""
    d = json.loads(data); out = []; words = None
    said = {o: checker.examine(c, d, o) for o in lab.OBSERVERS}
    if not any(ok for ok, _ in said.values()): return "NO", [said["ordinary"][1].decode()]
    if compile: im, words = image(data, c)
    bad = False
    for o, (ok, rec) in said.items():
        e = lab.reference(data, o); row = [o, "yes" if ok else rec.decode()]
        if ok and (e[0], e[1]) != (0, rec): bad = True; row.append("PREDICTS ANOTHER RECORD THAN THE EVALUATOR: " + first(e[1], rec))
        if compile and im is None: row.append("DOES NOT COMPILE: " + words[:300]); bad = bad or ok
        elif compile:
            g = lab.run(im, a1_emit.prepare(data, o)[1])
            if ok and (g[0], g[1]) != (0, rec): bad = True; row.append("IMAGE PRINTS ANOTHER RECORD, exit %s %s: %s" % (g[0], g[2][-120:], first(g[1], rec)))
        out.append(" | ".join(row))
    if words: out.append("warnings: " + words[:300])
    return "HOLE" if bad else "FINE", out

def first(a, b):
    x, y = a.splitlines(), b.splitlines(); n = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    p, q = (x + [b""])[n] if n <= len(x) else b"", (y + [b""])[n] if n <= len(y) else b""; k = next((i for i, (u, v) in enumerate(zip(p, q)) if u != v), min(len(p), len(q)))
    return "line %d of %d/%d: %r / %r" % (n + 1, len(x), len(y), p[max(0, k - 40):k + 50], q[max(0, k - 40):k + 50])

if __name__ == "__main__":
    v, rows = probe(load(sys.argv[3] if len(sys.argv) > 3 else HERE / "checker0.py"), Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes())
    print(*rows, v, sep="\n")
