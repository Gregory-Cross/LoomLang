#!/usr/bin/env python3
"""Which of the misreadings that edition 4's set doesn't notice are noticed by edition 3's frozen set, or by e3_gaps.py? Those rules are taken over from edition 3.
python3 e3view.py REPOSITORY      ev.py is first turned to the lines of edition 3 (E3-h: single digits, and the accesses of add and sub) and must agree with both."""
import gzip, hashlib, json, os, sys
import mis, trials
ROOT = sys.argv[1]
TURN = [
    ('            o = dict(digit_ranges=size_ranges(op, a, b, c, x.name, y.name))', '            o = dict(digit_reads=[dict(position=q, index=i, digit=z.n >> i & 1, reference=z.name) for i in range(max(a, b)) for q, z in ((1, x), (2, y)) if i < z.w])'),
    ('            return dict(number_(v), digit_ranges=ranges), v, (', '            return dict(number_(v), accesses=[dict(access="natural-payload", phase="Stage", position=q, reference=z.name) for q, z in ((1, x), (2, y))]), v, ('),
    ('wit = dict(digit_ranges=[], method="width"', 'wit = dict(digit_reads=[], method="width"'),
    ('digit_ranges=[dict(first=a - 1, last=first or 0, position=i, reference=z.name, sweep="compare") for i, z in ((1, x), (2, y))]', 'digit_reads=[dict(position=q, index=i, digit=z.n >> i & 1, reference=z.name, sweep="compare") for i in range(a - 1, (first or 0) - 1, -1) for q, z in ((1, x), (2, y))]'),
]
def turned(m=None):
    s = trials.changed(m) if m else trials.SRC
    for old, new in TURN:
        if s.count(old) != 1: return None
        s = s.replace(old, new)
    return s
E3 = os.path.join(ROOT, "compiler/m2/editions/E3/tests"); docs = []
rec = {}
for l in gzip.open(os.path.join(E3, "records.jsonl.gz")).read().split(b"\n")[:-1]: n, o, t = json.loads(l); rec[n, o] = t
for l in open(os.path.join(E3, "expected.jsonl"), encoding="utf-8").read().split("\n")[:-1]:
    r = json.loads(l); raw = open(os.path.join(E3, "documents", r["name"] + ".json"), "rb").read()
    docs.append(("set", r["name"], raw, {o: (a["exit"], a.get("sha256")) for o, a in r["answers"].items()}))
for r in json.load(open(os.path.join(ROOT, "compiler/m2/development/e3_gaps.json"), encoding="utf-8"))["rows"]:
    docs.append(("gaps", r["start"]["start"], json.dumps(r["start"], ensure_ascii=False).encode(), {o: tuple(r[o]) for o in ("ordinary", "linked-exact")}))
S = lambda t: hashlib.sha256(t.encode()).hexdigest()
def wrong(src, stop=True):
    space = {"__name__": "planted"}; exec(compile(src, "x", "exec"), space); out = {"set": [], "gaps": []}
    for kind, name, raw, due in docs:
        if stop and out[kind]: continue
        for o in ("linked-exact", "ordinary"):
            try: c, t = space["record"](raw, o)
            except (Exception, SystemExit): c, t = None, ""
            if c != due[o][0] or c == 0 and S(t) != due[o][1]: out[kind].append(name); break
    return out
base = wrong(turned(), False); print("unchanged:", len(docs), "documents,", {k: len(v) for k, v in base.items()}, "differ", base["set"][:5], base["gaps"][:5])
docs = [d for d in docs if d[1] not in base[d[0]]]
none = {l.split("\t")[0] for l in open("trials.tsv", encoding="utf-8") if l.split("\t")[2] == "0"}; count = {}
def place(m):
    s = turned(m); w = wrong(s) if s else None
    return m[0], "?" if w is None else "edition 3's set" if w["set"] else "e3_gaps.py" if w["gaps"] else "neither"
from multiprocessing import get_context
with get_context("fork").Pool(4) as pool:
    for no, k in pool.imap_unordered(place, [m for m in mis.M if m[0] in none], 1): count.setdefault(k, []).append(no)
for k, v in count.items(): print(k, len(v), " ".join(sorted(v)))
