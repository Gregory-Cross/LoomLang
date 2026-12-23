"""python3 -B more.py NOTATION.PY ROOT... : (1) every program found in *.json under the roots (also inside lists), there and back; (2) 1000 drawn texts with every spelling a document has no place for (comments, spacing, tuple labels, short binder names, again, comparebranch, const, choice): same program, one step to a fixed text; (3) planted faults."""
import collections, copy, importlib.util, json, pathlib, random, sys
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here)]
import draw
def loadmod(src):
    m = type(sys)("notation"); m.__file__ = sys.argv[1]; exec(compile(src, sys.argv[1], "exec"), m.__dict__); return m
SRC = pathlib.Path(sys.argv[1]).read_text(); N = loadmod(SRC)
def exact(a, b): return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) and list(a["definitions"]) == list(b["definitions"]) and all(list(a["definitions"][k]["sites"]) == list(b["definitions"][k]["sites"]) for k in a["definitions"])
found = {}; c = collections.Counter()
def search(x, name):
    if isinstance(x, dict):
        g = x.get("program", x)
        if isinstance(g, dict) and {"entry", "definitions"} <= set(g) and isinstance(g["definitions"], dict): found.setdefault(json.dumps(g), (g, name, (x.get("context") or {}).get("descriptors", {}).get("profile", "bare") if isinstance(x.get("context"), dict) else "bare")); return
        x = list(x.values())
    if isinstance(x, list):
        for y in x:
            if isinstance(y, (dict, list)): search(y, name)
for root in sys.argv[2:]:
    for f in sorted(pathlib.Path(root).rglob("*.json")):
        if f.stat().st_size > 8_000_000: c["files over 8 MB skipped"] += 1; continue
        try: search(json.loads(f.read_bytes()), f.name)
        except (ValueError, RecursionError): c["files not read"] += 1
for g, name, prof in found.values():
    for mode, kw in (("graph-only", dict(graph_only=True)), ("strict", dict(external_pool=True))):
        try: r = "same" if exact(g, N.parse(N.inverse(g), **kw)[0]) else "CHANGED"
        except Exception as x: r = "refused: " + str(x).split("expected")[-1][:50]
        c["%-10s %-10s %s" % (prof, mode, r)] += 1
print("programs found (distinct texts):", len(found)); [print("  %5d  %s" % (c[k], k)) for k in sorted(c)]
# 2. drawn texts
c = collections.Counter(); r = random.Random(374)
for i in range(1000):
    d = draw.document(i, "plain", seed=7, pairs=True); g = copy.deepcopy(d["program"]); w = N.word; out = ["# start %d" % i, "entry " + w(g["entry"])]
    out += ["choice %s %d" % (w(k), n) for k, n in d["declarations"]] + ["const %s %d # price nothing" % (w(k), v) for k, v in d["pool"].items() if isinstance(v, int)]
    for name, f in g["definitions"].items():
        joined = {}
        for s, n in f["sites"].items():
            if n[0] == "case_of" and n[2] == "order" and [a[0] for a in n[3]] == [0, 1, 2] and n[4] is None and f["sites"][n[1]][:2] == ["prim", "compare"]: joined[s] = n[1]
        out.append("def %s ( %s ) %s" % (w(name), " , ".join(map(w, f["parameters"])), "root " + w(f["root"]) if "root" in f else "rules"))
        base = N.inverse({"entry": name, "definitions": {name: f}}).splitlines()[2:-1]; lines = dict(zip(f["sites"], base[len(f.get("rules", [])):])); body = base[:len(f.get("rules", []))]
        for s, n in f["sites"].items():
            if s in joined.values(): continue
            t = lines[s]
            if s in joined: q = f["sites"][joined[s]][2]; t = "%s = comparebranch(%s)" % (w(s), ",".join(map(w, [joined[s], *q, *[a[1] for a in n[3]]]))); c["comparebranch"] += 1
            elif n[0] == "tuple" and r.random() < .5: t = "%s = tuple(%s)" % (w(s), ", ".join("f%d:%s" % (j, w(x)) for j, x in enumerate(n[1]))); c["labels"] += 1
            elif n[0] == "call" and n[1] == name: t = "%s = again(%s)" % (w(s), ",".join(map(w, n[2]))); c["again"] += 1
            elif n[0] == "local" and r.random() < .5: t = "%s = read %s" % (w(s), w(n[1].split(".", 1)[1])); c["short binder"] += 1
            body.append("\t " + t.strip() + r.choice(["", "  # note", " # end"]))
        out += body + ["end", ""]
    text = "\n".join(out)
    try: g2, _, data = N.parse(text, external_pool=True)
    except N.Error as x: c["refused: " + str(x).split("expected")[-1][:60]] += 1; continue
    ok = json.dumps(g2, sort_keys=True) == json.dumps(g, sort_keys=True); t2 = N.inverse(g2); c["program same" if ok else "program CHANGED"] += 1
    c["second text = first" if t2 == text else "second text differs from the first"] += 1; c["third text = second" if N.inverse(N.parse(t2, external_pool=True)[0]) == t2 else "third text DIFFERS"] += 1
print("drawn texts 1000:"); [print("  %5d  %s" % (c[k], k)) for k in sorted(c)]
# 3. planted faults: the comparison must see each one
if len(sys.argv) > 2:
    for what, a, b in (("else dropped", "('-' if n[4] is None else w(n[4]))", "'-'"), ("sites sorted", "for s,n in d['sites'].items():\n   k=n[0]\n   if k in ('local'", "for s,n in sorted(d['sites'].items()):\n   k=n[0]\n   if k in ('local'"), ("arms sorted", "for j,t in n[3])+',else:'", "for j,t in sorted(n[3]))+',else:'"),
                       ("deep pattern cut", "('' if not p[3] else ','+pt(p[3][0]))", "''"), ("operands swapped", "elif k=='prim':v=n[1]+args(n[2])", "elif k=='prim':v=n[1]+args(n[2][::-1])"), ("binder shortened", "+' '+w(n[1])\n   elif k=='prim'", "+' '+w(n[1].split('.')[-1])\n   elif k=='prim'")):
        assert SRC.count(a) == 1, what; M = loadmod(SRC.replace(a, b)); k = collections.Counter()
        for i in range(200):
            g = draw.document(i, "plain")["program"]
            try: k["same" if exact(g, M.parse(M.inverse(g), graph_only=True)[0]) else "seen (changed)"] += 1
            except ValueError: k["seen (refused)"] += 1
        print("planted: %-18s of 200 documents %s" % (what, dict(k)))
