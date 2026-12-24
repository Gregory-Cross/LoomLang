"""speed.py OLD NEW: ten starts, three times each, in turn, nothing beside it: processor time (least and most of three) and most memory."""
import sys, os, json, subprocess, hashlib, threading
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W); IM = sys.argv[1:]; src = open(W + "/hard.py").read(); ns = {"__file__": W + "/hard.py"}; sys.argv = ["x", "e"]; exec(src[:src.index("CASES = ")].replace("IM = sys.argv[1:]", 'IM = ["e"]'), ns)
doc, fn, lit = ns["doc"], ns["fn"], ns["lit"]; import importlib.util
def loop(n):
    L = lambda x: ["local", "w." + x]; return doc(dict(main=fn("s0", dict(s0=["call", "w", ["a", "b"]], a=["local", "main.p"], b=lit("k0"))), w=fn("look", dict(look=["case_of", "t", "order", [[1, "done"]], "again"], t=["prim", "compare", ["i1", "z"]], i1=L("i"), z=lit("k0"), done=L("s"), again=["call", "w", ["less", "more"]], less=["prim", "sub", ["i2", "o"]], i2=L("i"), o=lit(), more=["prim", "add", ["s1", "i3"]], s1=L("s"), i3=L("i")), "i", "s")), dict(n=n), "n")
def wide(k, m):   # m definitions, each with k sites that are read once
    D = {"d%d" % j: fn("r", dict(r=["tuple", ["x%d" % i for i in range(k)]], **{"x%d" % i: lit("k%d" % (i % 2)) for i in range(k)})) for j in range(m)}; D["main"] = fn("r", dict(r=["tuple", ["c%d" % j for j in range(m)]], **{"c%d" % j: ["call", "d%d" % j, ["a%d" % j]] for j in range(m)}, **{"a%d" % j: lit() for j in range(m)})); return doc(D, {})
big = lambda n: ns["add"](2 ** n - 1); refused = wide(20, 100); refused["program"]["definitions"]["d99"]["sites"]["x7"] = ["local", "main.no"]
names = [l.strip() for l in open(W + "/names.txt")] if os.path.exists(W + "/names.txt") else None
C = {"smallest start, 100 runs": (doc(dict(main=fn("r", dict(r=["local", "main.p"]))), {}), 100), "loop of 1,000 rounds": (loop(1000), 1), "loop of 6,000 rounds": (loop(6000), 1), "2,401 sites in one definition": (ns["lets"](1200, lambda j: "s%d" % j), 1), "12,001 sites in one definition": (ns["lets"](6000, lambda j: "s%d" % j), 1),
     "4,001 sites, names of 1,000 letters": (ns["lets"](2000, lambda j: "z" * 1000 + str(j)), 1), "100 definitions of 21 sites": (wide(20, 100), 1), "the same, refused": (refused, 5), "sum of 2^50000": (big(50000), 1), "value 20,000 deep": (ns["deep"](20000), 1)}
def feed(p, raw):
    try: p.stdin.write(raw); p.stdin.close()
    except OSError: pass
def bucket():
    n = 2000; s = {names[2 * j]: ["let", names[2 * j + 1], names[2 * j + 2]] for j in range(n)}; s.update({names[2 * j + 1]: lit() for j in range(n)}); s[names[2 * n]] = lit(); return doc(dict(main=fn(names[0], s)), {})
C["4,001 sites, names of one bucket"] = (bucket(), 1)
def once(im, raw, n):
    cpu = mem = 0; h = hashlib.sha256()
    for _ in range(n):
        p = subprocess.Popen([W + "/c/m", W + "/c/out", im, "d/t", "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); t = threading.Thread(target=lambda: feed(p, raw)); t.start(); size = 0
        while b := p.stdout.read(1 << 20): h.update(b); size += len(b)
        t.join(); p.wait(); x = open(W + "/c/out").read().split(); cpu += float(x[0]); mem = max(mem, int(x[1]))
    return cpu, mem / 1024, h.hexdigest(), size
PICK = os.environ.get("PICK"); C = {k: v for i, (k, v) in enumerate(C.items()) if not PICK or str(i) in PICK.split(",")}
for name, (d, n) in C.items():
    raw = json.dumps(d).encode(); got = {i: [] for i in IM}
    for _ in range(3):
        for i in IM: got[i].append(once(i, raw, n))
    same = len({x[2] for v in got.values() for x in v}) == 1
    print("%-38s" % name, " | ".join("%6.2f to %6.2f s %5d MB" % (min(x[0] for x in v), max(x[0] for x in v), max(x[1] for x in v)) for v in got.values()), "|", "same bytes" if same else "OTHER BYTES", v[0][3] if (v := got[IM[0]]) else "", flush=True)
