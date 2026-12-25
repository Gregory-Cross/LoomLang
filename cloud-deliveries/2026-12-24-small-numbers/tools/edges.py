"""Numbers at the edges of words: one program with every operation on x and y and on their results, the trial's compiled text beside today's. env S. argv: modes (; between), [planted fault]"""
import collections, itertools, json, os, pathlib, random, re, shutil, subprocess, sys; S = pathlib.Path(os.environ["S"]); sys.path[:0] = [str(S/"w"), str(S/"d/2026-12-24-bare-time/tools")]
import run as R, small; modes = sys.argv[1].split(";"); plant = sys.argv[2] if len(sys.argv) > 2 else ""
sites, top = {}, []; k = 0
def put(e): global k; k += 1; sites["s%d" % k] = e; return "s%d" % k
arg = lambda i: put(["get", put(["local", "main.x"]), put(["literal", "i%d" % i])])
for op in ("add", "sub", "mul", "divmod", "shr", "and", "or", "xor", "compare"): top.append(put(["prim", op, [arg(0), arg(1)]]))
top.append(put(["prim", "shl", [arg(0), arg(2)]])); top.append(put(["prim", "shr", [arg(0), arg(2)]]))
for a, b in (("mul", "add"), ("add", "sub"), ("add", "compare"), ("mul", "divmod"), ("or", "add"), ("shl", "xor"), ("shl", "sub")): top.append(put(["prim", b, [put(["prim", a, [arg(0), arg(2 if a == "shl" else 1)]]), arg(0)]]))
sites["r"] = ["tuple", top]; base = json.loads(open(S/"st-20-ramsey-graph/input-1.start.json").read())
def doc(x, y, z):
    pool, at = {}, {}
    def n(v): return at.setdefault(v, "n%d" % v)
    for v in (0, 1, 2, x, y, z): pool[n(v)] = v
    # the literals i0, i1, i2 are the pool's 0, 1, 2
    s = json.loads(json.dumps(sites).replace('"i0"', '"%s"' % n(0)).replace('"i1"', '"%s"' % n(1)).replace('"i2"', '"%s"' % n(2)))
    d = json.loads(json.dumps(base)); pool["in"] = ["tuple", [n(x), n(y), n(z)]]; d["pool"] = pool; d["admissions"] = {"input": "in"}; d["program"] = {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": "r", "sites": s}}}
    d["grant"] = {"W": 10**8, "C": 10**8}; d["selection"] = ["main", "entry", 1]; d["declarations"] = []; return d
def raw(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
shutil.rmtree(S/"exe/note/edge", ignore_errors=True); at = S/"tmp/edges"; shutil.rmtree(at, ignore_errors=True); (at).mkdir(parents=True); (at/"list").write_text("edge\t%s\n" % (at/"d.json")); (at/"d.json").write_bytes(raw(doc(5, 3, 2)))
if not (S/"exe/note/edge/program").exists():
    shutil.copy(at/"list", S/"lists/edge.tsv"); subprocess.run([sys.executable, "-B", str(S/"d/2026-12-24-bare-time/tools/make.py"), "note", "note", "note", "edge.tsv", "0", "1"], check=True)
E = sorted({0, 1, 2, 3} | {2**k + d for k in (31, 32, 33, 61, 62, 63, 64, 65, 126, 127) for d in (-1, 0, 1)}); rnd = random.Random(1); pairs = list(itertools.product(E, E)); rnd.shuffle(pairs); pairs = pairs[:int(os.environ.get("N", 150))]
tally, bad = collections.Counter(), []; pre = lambda s, c: sorted(l[c:] for l in s.splitlines() if l[c:].split(" ")[0] in ("ending", "answer", "paid"))
def one(j):
    i, (x, y) = j; d = doc(x, y, (0, 1, 2, 31, 32, 62, 63, 64, 65)[i % 9]); e = R.run([str(S/"exe/note/edge/program")], small_offer(d))[3].decode(); want = pre("\n".join(l for l in e.splitlines() if l.startswith("loom note ")), 10); out = []
    for m in modes:
        o = at/str(i); small.compile_(d, o, **dict(a.split("=", 1) for a in m.split()), plant=plant); q = subprocess.run([str(o/"p"), str(o/"input"), "100000000", "100000000"], capture_output=True, text=True); got = pre(q.stdout, 0)
        out.append((got == want and "left 0" in q.stderr, m, (x, y), got, want, q.stderr))
    return out
def small_offer(d): return R.a1_emit.prepare(raw(d), "ordinary")[1]
from concurrent.futures import ProcessPoolExecutor
with ProcessPoolExecutor(4) as x:
    for r in x.map(one, enumerate(pairs)):
        for ok, *rest in r: tally[("same " if ok else "DIFFERENT ") + rest[0]] += 1; bad += [] if ok else [rest]
print(dict(tally)); [print(str(b)[:700]) for b in bad[:2]]
