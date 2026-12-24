"""steps.py HERE A N : time and memory of a loop of N turns in the checker"""
import sys, time, resource; sys.path.insert(0, sys.argv[1])
from look import *
A = Path(sys.argv[2]); ck = load(A / "checker.py"); n = int(sys.argv[3]); d = json.loads((A / "bases/add.json").read_bytes())
d["pool"]["n"] = n; d["admissions"] = dict(h="n"); d["grant"] = dict(W=10**9, C=10**9)
d["program"]["definitions"] = {"d": dict(parameters=["p"], root="c", sites={"c": ["call", "f", ["i"]], "i": ["local", "d.p"]}),
  "f": dict(parameters=["p"], root="a", sites={"a": ["case_of", "s", "order", [[2, "t"]], "e"], "s": ["prim", "compare", ["l", "z"]], "l": ["local", "f.p"], "z": ["literal", "z"], "t": ["call", "f", ["m"]], "m": ["prim", "sub", ["k", "o"]], "k": ["local", "f.p"], "o": ["literal", "one"], "e": ["local", "f.p"]})}
raw = a1_emit.written(d); t = lab.text(raw); a = time.time(); m = ck.read_text(t, d); ck.check_caps(m, d); M = ck.Machine(m, d, 10**9); end = M.run(); b = time.time()
r = M.printer.render("ordinary", end[0], end[1]); c = time.time()
im, _ = image(raw, t); u = time.time(); g = lab.run(im, a1_emit.prepare(raw, "ordinary")[1], 120)
print("%d turns, %d steps: %.1f s to run, %.1f s to print, %d bytes of record, %d MB; the image %.1f s, exit %s, %s" % (n, end[2], b - a, c - b, len(r), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, time.time() - u, g[0], "the same" if g[1] == r else "OTHER"))
