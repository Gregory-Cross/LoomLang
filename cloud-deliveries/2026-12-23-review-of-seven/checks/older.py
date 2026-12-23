"""older.py REPO MAIN NEW [probe] : every run of the 13 suites (run.py's own plans), the 132 starts of the Lean text and their copies in which
definitions, choices, sites and parameters get the seven names: exit, stdout and stderr of NEW against MAIN."""
import collections, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; repo, a, b = sys.argv[1:4]; sys.path.insert(0, repo + "/reference/ocaml"); import run
jobs = [(n, [k, ob, *rest], None) for n, (starts, _) in run.SUITES.items() for k, allowed, *rest in starts({}) for ob in allowed]
SEVEN = ["mul", "divmod", "shl", "shr", "and", "or", "xor"]
def renamed(d, shift):
    """whole words of the program change: definitions first, then declared choices, then sites, as far as seven names go round"""
    p = d["program"]
    if not (isinstance(d["declarations"], list) and all(isinstance(c, list) and c for c in d["declarations"])): return None
    names = list(p["definitions"]) + [c[0] for c in d["declarations"]]; new = dict(zip(names, (SEVEN * 2)[shift:]))
    if len(set(new.values())) < len(new): return None
    t = {}
    for dn, x in p["definitions"].items():
        for n, s in enumerate([s for s in x["sites"] if s not in x["parameters"]][:7]): t[dn, s] = SEVEN[(n + shift) % 7]
        for q in x["parameters"]:
            if q in [t.get((dn, s), s) for s in x["sites"]]: return None
    S = lambda dn, s: t.get((dn, s), s) if s is not None else None
    def loc(v):
        q = v.split("."); return ".".join([new.get(q[0], q[0])] + ([S(q[0], q[1])] + q[2:] if (q[0], q[1]) in t and len(q) in (2, 3) else q[1:]))
    def pat(x): return x if x[0] == "var" else [x[0], new.get(x[1], x[1]), x[2], [pat(y) for y in x[3]]]
    out = {}
    for dn, x in p["definitions"].items():
        f = lambda s: S(dn, s); q = {}
        for s, e in x["sites"].items():
            k = e[0]
            q[f(s)] = [k, loc(e[1])] if k == "local" else e if k == "literal" else [k, e[1], [f(u) for u in e[2]]] if k == "prim" else [k, [f(u) for u in e[1]]] if k == "tuple" else \
              [k, new.get(e[1], e[1]), e[2], f(e[3])] if k == "case" else [k, new.get(e[1], e[1]), [f(u) for u in e[2]]] if k == "call" else [k, f(e[1]), new.get(e[2], e[2]), [[n, f(u)] for n, u in e[3]], f(e[4])] if k == "case_of" else [k, *map(f, e[1:])]
        y = dict(x, sites=q)
        if "root" in x: y["root"] = f(x["root"])
        else: y["rules"] = [dict(r, patterns=[pat(z) for z in r["patterns"]], body=f(r["body"])) for r in x["rules"]]
        out[new[dn]] = y
    def case(e): return ["case", new.get(e[1], e[1]), *e[2:]] if isinstance(e, list) and e[0] == "case" else e
    sel = lambda s: [new.get(s[0], s[0]), S(s[0], s[1]), s[2]]
    c = dict(d["context"])
    if isinstance(c["schedule"], dict): c["schedule"] = dict(c["schedule"], selection=sel(c["schedule"]["selection"]))
    return dict(d, context=c, pool={k: case(v) for k, v in d["pool"].items()}, declarations=[[new[n], *r] for n, *r in d["declarations"]], selection=sel(d["selection"]), program=dict(entry=new[p["entry"]], definitions=out))
lean = [json.loads(l) for l in open(repo + "/reference/lean/E3/checks/starts.jsonl", encoding="utf-8")]; skipped = 0
for d in lean:
    for name, x in [("lean", d)] + [("lean, seven names %d" % i, r) for i in range(7) for r in [renamed(d, i)]]:
        if x is None: skipped += 1; continue
        t = json.dumps(x, ensure_ascii=False).encode()
        for ob in ("ordinary", "linked-exact"): jobs.append((name[:17], [d["batch"] + "/" + d["start"], ob, "program-stdin", str(len(t))], t))
def one(j):
    r = [subprocess.run([e, *j[1]], input=j[2] or b"", capture_output=True, timeout=60) for e in (a, b)]
    r = [(p.returncode, p.stdout, p.stderr) for p in r]; return j[0], r[0] == r[1], r[0][0], j[1][:2]
t = collections.defaultdict(collections.Counter); bad = []
with ThreadPoolExecutor(4) as pool:
    for n, ok, code, key in pool.map(one, jobs):
        t[n]["equal" if ok else "DIFFERENT"] += 1; t[n]["exit %d" % code] += 1
        if not ok: bad.append((n, key))
for n in t: print("%-20s" % n, dict(t[n]))
print("runs", len(jobs), "different", len(bad), bad[:5], "renamings not possible", skipped); sys.exit(bool(bad))
