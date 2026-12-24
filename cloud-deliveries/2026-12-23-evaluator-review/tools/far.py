"""far.py OLD NEW : inputs at the limits, one process for each, exit and digest of the record, both evaluators. Under the pinned OCaml version (images -55)."""
import hashlib, json, random, resource, subprocess, sys, time, concurrent.futures as cf
sys.set_int_max_str_digits(0); old, new = sys.argv[1:3]; ONLY = sys.argv[3:]
def doc(defs, pool={}, inp="k0", decl=[], prof="a3b-pair", W=10**12, entry="main", batch="far", start="s", builtin=[]):
    return dict(batch=batch, start=start, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=prof), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict({"k0": 0, "k1": 1}, **pool), admissions={"h": inp}, offered=["h"], grant=dict(W=W, C=W), declarations=decl, program=dict(entry=entry, definitions=defs), selection=[entry, "entry", 1], builtin_pool=builtin)
fn = lambda root, sites, *p: dict(parameters=list(p or ("p",)), root=root, sites=sites)
L = ["literal", "k1"]; C = {}
one = lambda n: doc({"main": fn("r", {"r": ["call", n, []] if 0 else ["call", n, ["a"]], "a": L}), n: fn("r", dict(r=L))})
for z in (262143, 262144, 1000000, 2600000): C["definition %d" % z] = one("n" * z)
C["definition, tildes 2600000"] = one("~" * 2600000); C["definition, slashes 1000000"] = one("/" * 1000000)
C["definition, 4-byte letters 2.6 MB"] = one("\U0001d54a" * 650000)
C["site 1000000"] = doc(dict(main=fn("s" * 1000000, {"s" * 1000000: L}))); C["pool 2600000"] = doc(dict(main=fn("r", dict(r=L))), {"p" * 2600000: 7}); C["pool 7900000"] = doc(dict(main=fn("r", dict(r=L))), {"p" * 7900000: 7})
C["unknown member 7900000"] = dict(doc(dict(main=fn("r", dict(r=L)))), **{"q" * 7900000: 1}); C["unknown member, tildes 7900000"] = dict(doc(dict(main=fn("r", dict(r=L)))), **{"~" * 7900000: 1})
C["profile 7900000"] = doc(dict(main=fn("r", dict(r=L))), prof="q" * 7900000); C["profile %s%n"] = doc(dict(main=fn("r", dict(r=L))), prof="%s%n%d\"".replace('"', "'"))
C["parameter 2600000"] = doc(dict(main=fn("r", dict(r=["local", "main." + "p" * 2600000]), "p" * 2600000)))
C["number of 20000 digits"] = doc(dict(main=fn("r", dict(r=["prim", "add", ["a", "b"]], a=["local", "main.p"], b=L))), {"big": 10**20000 - 1}, "big")
m = 60000; C["tuple of 60000"] = doc(dict(main=fn("r", dict(r=["get", "t", "i"], t=["local", "main.p"], i=["literal", "k1"]))), {"t": ["tuple", ["k1"] * m]}, "t")
def chain(n): s = {"s%d" % j: ["let", "i%d" % j, "s%d" % (j + 1)] for j in range(n)}; s.update({"i%d" % j: L for j in range(n)}); s["s%d" % n] = L; return doc(dict(main=fn("s0", s)))
C["chain of 6000 let"] = chain(6000)
def deep(n): s = {"s%d" % j: ["tuple", ["s%d" % (j + 1)]] for j in range(n)}; s["s%d" % n] = L; return doc(dict(main=fn("s0", s)))
C["1500 nested tuples"] = deep(1500)
def calls(n): return doc(dict({"d%d" % j: fn("r", dict(r=["call", "d%d" % (j + 1), ["a"]], a=["local", "d%d.p" % j])) for j in range(n)}, **{"d%d" % n: fn("r", dict(r=L))}), entry="d0")
C["1500 definitions, every site named r and a"] = calls(1500)
rec = fn("r", dict(r=["prim", "add", ["c", "o"]], o=L, c=["call", "g", ["m"]], m=["local", "f.q"]), "q")
g = dict(parameters=["x"], root="z", sites=dict(z=["case_of", "t", "order", [[1, "d"]], "e"], t=["prim", "compare", ["x1", "k"]], x1=["local", "g.x"], k=["literal", "k0"], d=["literal", "k0"], e=["call", "f", ["s"]], s=["prim", "sub", ["x2", "o"]], x2=["local", "g.x"], o=L))
C["no jump, 300 open calls"] = doc(dict(main=fn("r", dict(r=["call", "g", ["a"]], a=["local", "main.p"])), f=rec, g=g), {"n": 300}, "n")
def run(img, key, obs, raw):
    t = time.time()
    try: p = subprocess.run([img, key, obs, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=50)
    except subprocess.TimeoutExpired: return ("slow", 0, "", ""), 50
    except OSError as e: return ("not started", 0, "", str(e)[:60]), 0
    return (p.returncode, len(p.stdout), hashlib.sha256(p.stdout).hexdigest()[:12], hashlib.sha256(p.stderr).hexdigest()[:8] + " " + p.stderr[:60].decode("utf-8", "replace") + "..." + p.stderr[-50:].decode("utf-8", "replace") if p.stderr else ""), time.time() - t
def case(n):
    d = C[n]; raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); (a, s), (b, t) = (run(i, d["batch"] + "/" + d["start"], "ordinary", raw) for i in (old, new))
    return "%-9s %-48s %8d B  old %s %.1f s | new %s %.1f s%s" % ("SAME" if a[:3] == b[:3] else "DIFFERENT", n, len(raw), a[:3], s, b[:3], t, "" if a[3] == b[3] else "\n     words: %r -> %r" % (a[3], b[3]))
with cf.ThreadPoolExecutor(2) as x: [print(l, flush=True) for l in x.map(case, [n for n in C if not ONLY or any(o in n for o in ONLY)])]
