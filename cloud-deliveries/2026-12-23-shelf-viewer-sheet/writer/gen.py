"""gen.py TREE OUTFOLDER SEED PER_BASE: every start in the tree's JSON files, then seeded mutants of varied bases.

Writes starts.jsonl and mutants.jsonl: {id, doc (the text), what}. Uses no file of the patch's author."""
import copy, json, random, sys
from pathlib import Path
tree, out, seed, per = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
sys.set_int_max_str_digits(0)
text = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
def starts_in(x):
    todo = [x]
    while todo:
        x = todo.pop()
        if isinstance(x, dict):
            if isinstance(x.get("context"), dict) and "program" in x: yield x
            todo += x.values()
        elif isinstance(x, list): todo += x
rows, seen, files = [], set(), 0
for p in sorted(tree.rglob("*.json*")):
    raw = p.read_bytes()
    try: docs = [json.loads(raw)] if p.suffix == ".json" else [json.loads(l) for l in raw.splitlines() if l.strip()]
    except ValueError: continue
    found = [s for d in docs for s in starts_in(d)]
    files += bool(found)
    if len(docs) == 1 and found and found[0] is docs[0]: # a file that is one start: its own bytes too
        t = raw.decode("utf-8")
        if t not in seen: seen.add(t); rows.append((p.relative_to(tree).as_posix() + " bytes", t, docs[0]))
    for i, s in enumerate(found):
        t = text(s) + "\n"
        if t not in seen: seen.add(t); rows.append((p.relative_to(tree).as_posix() + "#%d" % i, t, s))
with open(out / "starts.jsonl", "w", encoding="utf-8") as f:
    for n, t, _ in rows: f.write(json.dumps(dict(id=n, doc=t, what="as written")) + "\n")
# Bases: for each (profile, kinds of site, special members) the smallest document; then up to 36 spread over the profiles.
groups = {}
for n, t, s in rows:
    try:
        kinds = frozenset(x[0] if x[0] != "prim" else x[1] for d in s["program"]["definitions"].values() for x in d["sites"].values())
        key = (s["context"]["descriptors"]["profile"], kinds, "reading" in s, "fixture_key" in s, any("rules" in d for d in s["program"]["definitions"].values()), type(s["context"]["schedule"]) is dict)
        hash(key)
    except (KeyError, TypeError, AttributeError, IndexError): continue
    if len(t) < 12000 and (key not in groups or len(t) < len(groups[key][1])): groups[key] = (n, t, s)
rng = random.Random(seed)
byprofile = {}
for k, v in sorted(groups.items(), key=lambda kv: (str(kv[0][0]), sorted(kv[0][1]), str(kv[0][2:]))): byprofile.setdefault(str(k[0]), []).append(v)
bases = []
for v in byprofile.values(): rng.shuffle(v)
while len(bases) < 36 and any(byprofile.values()):
    for p in list(byprofile):
        if byprofile[p] and len(bases) < 36: bases.append(byprofile[p].pop())
def places(x, at=()):
    yield at
    if isinstance(x, dict):
        for k, v in x.items(): yield from places(v, at + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from places(v, at + (i,))
def put(d, at, f):
    d = copy.deepcopy(d)
    if not at: return f(None, d)
    h = d
    for k in at[:-1]: h = h[k]
    f(h, at[-1])
    return d
VALUES = [None, True, 0, 7, -1, 1.5, "", "zz", [], {}, ["zz"], [[]], {"zz": 1}, [None], "schön"]
def mutants(d):
    for at in places(d):
        yield at, "delete", (lambda at=at: put(d, at, lambda h, k: h.__delitem__(k))) if at else None
        for v in VALUES: yield at, "value " + text(v), lambda at=at, v=v: put(d, at, lambda h, k: h.__setitem__(k, copy.deepcopy(v))) if at else v
        h = d
        for k in at: h = h[k]
        if isinstance(h, dict):
            yield at, "extra", lambda at=at: put(d, at + ("zz",), lambda h, k: h.__setitem__(k, 1))
        if isinstance(h, list):
            yield at, "longer", lambda at=at: put(d, at + (0,), lambda h, k: h.append("zz"))
            yield at, "shorter", lambda at=at: put(d, at + (0,), lambda h, k: h and h.pop())
        if at and isinstance(at[-1], str):
            def rename(at=at):
                def f(h, k):
                    items = [(k + "x" if a == k else a, b) for a, b in h.items()]
                    h.clear(); h.update(items)
                return put(d, at, f)
            yield at, "rename", rename
        if isinstance(h, str): yield at, "wrong reference", lambda at=at, h=h: put(d, at, lambda g, k: g.__setitem__(k, h + "?"))
def pointer(at): return "".join("/" + str(k).replace("~", "~0").replace("/", "~1") for k in at)
count = 0
with open(out / "mutants.jsonl", "w", encoding="utf-8") as f:
    for b, (n, t, d) in enumerate(bases):
        every = [(at, w, m) for at, w, m in mutants(d) if m]
        by = {}
        for e in every: by.setdefault(e[0], []).append(e)
        chosen = [rng.choice(v) for v in by.values()] # each place at least once
        outer = [e for e in every if len(e[0]) <= 5 and (e[1] in ("delete", "rename", "extra") or e[1].startswith("value"))]
        chosen += rng.sample(outer, min(len(outer), per)) + rng.sample(every, min(len(every), per))
        for at, w, m in chosen:
            x = m()
            if rng.random() < .15: # a second fault
                more = [e for e in mutants(x) if e[2]]
                at2, w2, m2 = rng.choice(more)
                x = m2(); at, w = at, w + " ; " + pointer(at2) + " " + w2
            t = text(x) + "\n"
            if t in seen: continue
            seen.add(t); count += 1
            f.write(json.dumps(dict(id="M%d:%d" % (b, count), base=n, doc=t, what=pointer(at) + " " + w)) + "\n")
print(json.dumps(dict(files=files, starts=len(rows), bases=len(bases), profiles=sorted({b[2]["context"]["descriptors"]["profile"] for b in bases}), mutants=count)))
