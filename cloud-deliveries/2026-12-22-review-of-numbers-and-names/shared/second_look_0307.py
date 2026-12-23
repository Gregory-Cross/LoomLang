"""Second look at 0307 by the coordinator. python3 -B second_look_0307.py REF AUTHOR_FOLDER
For each of the 40: the present evaluator gives the author's OLD bytes; EXPECTED equals OLD once `interned` is taken away and every name of a value is
masked; the committed formations are named 1, 2, 3, ... in order; every other name was given before or is a name of the document."""
import json, re, sys
import ref
R, F = sys.argv[1:3]
part = lambda b: open(F + "/" + b["file"], "rb").read()[b["offset"]:b["offset"] + b["bytes"]]
def strip(v, names):
    if v in (["canonical", "natural-zero"], ["builtin", "empty-tuple"], ["builtin", "none"]): return "NAME"
    if isinstance(v, list):
        if len(v) == 2 and v[0] == "formed": names.append(v[1]); return "NAME"
        return [strip(x, names) for x in v]
    if isinstance(v, dict): return {k: strip(x, names) for k, x in v.items() if k != "interned"}
    return "NAME" if isinstance(v, str) and v in LABELS else v
def formed(line):  # names that this commit gives: stage slots with a header
    out = []
    for f in line.get("fragments", []):
        if f.get("phase") == "Stage" and "slots" in json.dumps(f): out += [json.loads(x)[1] for x in re.findall(r'"reference":\s*(\["formed", \d+\])', json.dumps(f))][-1:]
    return out
def check(start, old, new):
    global LABELS
    d = json.loads(start); LABELS = set(d["pool"]) | {"empty", "none", "zero"}
    bad = [] if ref.run(R, start, "linked-exact")[1] == old else ["old"]
    o, n = ref.records(old), ref.records(new); top = 0; given = []
    if b"interned" in new: bad.append("interned kept")
    if len(o) != len(n): return bad + ["lines"], 0
    for x, y in zip(o, n):
        seen = []
        if strip(x, []) != strip(y, seen): bad.append("other than names")
        for k in sorted(set(seen)):
            if k == top + 1: top = k; given.append(k)
            elif k > top: bad.append("name %d before its turn" % k)
    commits = sum(any(f.get("phase") == "Stage" and "interned" in json.dumps(f) for f in x.get("fragments", [])) and any(f.get("phase") == "Commit" for f in x["fragments"]) for x in o)
    if commits != top: bad.append("formations %d, names %d" % (commits, top))
    return bad, top
rows = json.load(open(F + "/EXPECTED-INDEX.json")); total = faults = 0; caught = 0; tried = 0
for r in rows:
    s, o, n = part(r["start_bytes"]), part(r["old"]), part(r["expected"]); b, k = check(s, o, n); total += k
    if b: faults += 1; print(r["start"], b[:3])
    if k > 1: tried += 1; caught += bool(check(s, o, re.sub(rb'\["formed",%d\]' % k, b'["formed",%d]' % (k + 1), n))[0])
print("records", len(rows), "with a fault", faults, "formations", total, "| planted (last name one too high) seen in %d of %d" % (caught, tried))
