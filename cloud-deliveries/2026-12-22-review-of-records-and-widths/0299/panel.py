"""Compiled image against evaluator, whole stream and exit, both observers, for many starts.

usage: python3 -B panel.py REPOSITORY TOOLS EVALUATOR SHIM NEW_FOLDER PROGRAMS.jsonl [--mode development] [--take N] [--from K] [--plant UNIT OLD NEW] [--save FILE]
Each line has "text", a start document; starts with rules are left out, since the compiler refuses them. Descriptor labels are set to
K0 and H0 mechanically, as the image demands. --take N picks N starts spread evenly over profile, ending, last row and events.
One image serves all starts with one subject record. Prints a line for each difference."""
import argparse, collections, hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
p = argparse.ArgumentParser(); [p.add_argument(x) for x in ("repo", "tools", "exe", "shim", "out", "file")]
p.add_argument("--mode", default="production"); p.add_argument("--take", type=int); p.add_argument("--from", type=int, default=0, dest="start"); p.add_argument("--plant", nargs=3, action="append", default=[]); p.add_argument("--save"); p.add_argument("--quiet", action="store_true")
a = p.parse_args(); sys.path.insert(0, a.tools); import compiled as C
def ruled(d): return any("rules" in v for v in d["program"]["definitions"].values())
rows = [json.loads(l) for l in open(a.file, encoding="utf-8")]; docs = []
for r in rows:
    d = json.loads(r["text"])
    if not ruled(d): d["context"]["descriptors"].update(canonical="K0", hash="H0"); docs.append((r, d))
total = len(docs)
if a.take:
    g = collections.defaultdict(list)
    for r, d in docs: e = r.get("events") or [[0, 0, "-"]]; g[(d["context"]["descriptors"]["profile"], r.get("status"), e[-1][2], min(4, len(e) // 4))].append((r, d))
    docs = []; k = 0
    while len(docs) < min(a.take, total):
        docs += [v[k] for v in g.values() if len(v) > k]; k += 1
    docs = docs[:a.take]
docs = docs[a.start:]
c = C.Compiler(a.repo, a.shim, a.out); edits = tuple(map(tuple, a.plant)); groups = collections.defaultdict(list)
for r, d in docs:
    try: key = c.e.prepare(C.raw(d), "ordinary")[0]                        # the subject record is all that an image binds
    except Exception: key = d["start"]
    groups[key].append((r, d))
def one(g):
    out = []
    try: q = c.build(g[0][1], a.mode, edits)
    except Exception as e: return [(r, d, "NOT COMPILED %s" % str(e)[:140], "") for r, d in g]
    for r, d in g:
        for o in ("ordinary", "linked-exact"):
            try: x, y = C.run(q, c.wire(d, o)), C.reference(a.exe, d, o); s = "same" if x[:2] == y[:2] else "DIFFER"
            except Exception as e: x = y = (type(e).__name__, b"", str(e)[:100]); s = "ERROR"
            n = next((i for i, (u, v) in enumerate(zip(x[1].splitlines(), y[1].splitlines())) if u != v), min(x[1].count(b"\n"), y[1].count(b"\n")))
            out.append((r, d, s, "" if s == "same" else "%s exit %s/%s line %d of %d/%d image: %s evaluator: %s" % (o, x[0], y[0], n, x[1].count(b"\n"), y[1].count(b"\n"), x[2][:120].strip(), y[2][:120].strip())))
    q.unlink(); return out
n = collections.Counter(); seen = set(); bad = []; kinds = collections.Counter()
with ThreadPoolExecutor(2) as pool:
    for out in pool.map(one, groups.values()):
        for r, d, s, t in out:
            n[s.split(" ")[0]] += 1
            if s == "same": kinds[d["context"]["descriptors"]["profile"] + " " + str(r.get("status"))] += 1
            else:
                k = d["start"]; bad.append(k)
                if s.startswith("NOT") and n["NOT"] < 8 or not s.startswith("NOT") and not a.quiet and len(set(bad)) < 15: print(k, s, t)
if a.save: json.dump([r for r, d in docs if d["start"] in set(bad)], open(a.save, "w"))
print(a.mode, edits, "| starts without rules", total, "| taken", len(docs), "| images", len(groups), "| runs", dict(n), "| starts that differ", len(set(bad)))
if not edits: print("same runs by profile and ending:", dict(sorted(kinds.items())))
