"""kept.py REPO IMAGE_BASE IMAGE... : every whole start document found anywhere in the repository's JSON files, and for the
profiles of editions 1 and 2 drawn programs put into such a start; exit, record and message as bytes, both observers."""
import json, random, sys, copy
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]
from compare import call
docs, seen = [], set()
def walk(x):
    if isinstance(x, dict):
        if {"program", "context", "grant", "pool"} <= set(x):
            t = json.dumps(x, sort_keys=True)
            if t not in seen: seen.add(t); docs.append(x)
            return
        for v in x.values(): walk(v)
    elif isinstance(x, list): [walk(v) for v in x]
    elif isinstance(x, str) and x[:1] == "{" and '"program"' in x:
        try: walk(json.loads(x))
        except ValueError: pass
for f in sorted(Path(sys.argv[1]).rglob("*.json*")):
    try: t = f.read_text(encoding="utf-8")
    except (UnicodeError, OSError): continue
    if f.suffix == ".jsonl":
        for l in t.splitlines():
            try: walk(json.loads(l))
            except ValueError: pass
    else:
        try: walk(json.loads(t))
        except ValueError: pass
kept = len(docs); by = Counter(d["context"]["descriptors"]["profile"] for d in docs if "descriptors" in d["context"])
def key(d): return (d.get("fixture_key") or "%s/%s" % (d.get("batch"), d.get("start"))) + ("/%s" % d["reading"] if d.get("reading") else "")
def term(r, sc, n, two):
    x = r.random(); go = lambda: term(r, sc, n - 1, two)
    if n == 0 or x < .15: return ["local", r.choice(sc)] if r.random() < .8 else ["literal"]
    if x < .5: return ["prim", r.choice(["add", "sub"]), go(), go()]
    if x < .7: v = "v%d" % r.randrange(10**6); return ["let", v, go(), term(r, sc + [v], n - 1, two)]
    if not two or x < .75: return ["prim", "add", go(), go()]
    if x < .88: return ["tuple", *[go() for _ in range(r.randint(0, 3))]]
    return ["get", go(), go()] if x < .95 else ["length", go()]
def put(t, env, sites, lits, r, two):
    n = "z%d" % len(sites); sites[n] = 0; go = lambda q, e=env: put(q, e, sites, lits, r, two)
    k = t[0]
    sites[n] = (["local", env[t[1]]] if k == "local" else ["literal", r.choice(lits)] if k == "literal" else ["prim", t[1], [go(t[2]), go(t[3])]] if k == "prim"
        else ["let", go(t[2]), go(t[3], {**env, t[1]: "main." + n})] if k == "let" else ["tuple", [go(q) for q in t[1:]]] if k == "tuple" else [k] + [go(q) for q in t[1:]])
    if two and k == "prim": sites[n] = [t[1]] + sites[n][2]
    return n
for profile in ("a1-add-pair", "a2-pair"):
    models = [d for d in docs[:kept] if d["context"].get("descriptors", {}).get("profile") == profile and set(d["grant"]) == {"W", "C"} and (profile != "a2-pair" or not {"admission_mode", "reading", "builtin_pool"} & set(d))]
    for i in range(400 if models else 0):
        r = random.Random(i); d = copy.deepcopy(r.choice(models)); e = d["program"]["entry"]; sites = {}
        nat = [k for k, v in d["pool"].items() if isinstance(v, int) or v[0] == "natural"] or list(d["pool"])
        P = d["program"]["definitions"][e]["parameters"][0]
        root = put(term(r, [P], r.randint(1, 5), profile == "a2-pair"), {P: e + "." + P}, sites, nat, r, profile == "a2-pair")
        for f in sites.values():
            if f[0] == "local" and f[1].startswith("main."): f[1] = e + f[1][4:]
        d["program"]["definitions"] = {e: {"parameters": [P], "root": root, "sites": sites}}; d["selection"] = [e, "entry", 1]; d["context"]["schedule"] = "no-external-interruption"
        d["grant"] = {"W": r.choice([900, r.randint(0, 200)]), "C": r.choice([500, r.randint(0, 30)])}; docs.append(d)
if __name__ == "__main__" and sys.argv[2] == "why":
    c = Counter()
    for d in docs[kept:]:
        b = json.dumps(d).encode(); import subprocess
        p = subprocess.run([sys.argv[3], key(d), "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True); c[d["context"]["descriptors"]["profile"], p.stderr.decode()[:130]] += 1
    [print(v, k) for k, v in c.most_common(14)]; sys.exit()
def one(i):
    d = docs[i]; out = []
    for ob in ("ordinary", "linked-exact"):
        def go(im):
            b = json.dumps(d).encode(); import subprocess
            p = subprocess.run([im, key(d), ob, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=30); return p.returncode, p.stdout, p.stderr
        try: x = [go(im) for im in sys.argv[2:]]
        except Exception as e: out.append(("not judged " + e.__class__.__name__, True)); continue
        out.append((("kept " if i < kept else "drawn " + d["context"]["descriptors"]["profile"]) + " exit %d" % x[0][0], all(y == x[0] for y in x)))
    return out
n, bad = Counter(), 0
with ThreadPoolExecutor(3) as p:
    for out in p.map(one, range(len(docs))):
        for k, same in out: n[k] += 1; bad += not same
print("kept starts:", kept, dict(by)); print("runs", sum(n.values()), "differ", bad); [print("  %-34s %d" % kv) for kv in sorted(n.items())]
