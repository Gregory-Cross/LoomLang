"""cmp.py CASES OLD NEW [REFERENCE]: outcomes old against new, by kind; exits 1 at a changed verdict, digest or lost exception.

With REFERENCE (from ref.py): each new text beside what the evaluator says."""
import collections, json, re, sys
rows = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
what = {c["id"]: c["what"] for c in rows(sys.argv[1])}
old, new = rows(sys.argv[2]), rows(sys.argv[3])
ref = {r["id"]: r for r in rows(sys.argv[4])} if len(sys.argv) > 4 else {}
assert [r["id"] for r in old] == [r["id"] for r in new] and len(old) == len(what)
def place(t):
    m = re.match(r"Prepare (document root|/.*?): (missing|expected)", t) or re.match(r"Prepare (document root)", t)
    return ("<document>" if m[1] == "document root" else m[1]) if m else "?"
def reference_place(t):
    m = re.search(r" at (<document>|/.*)$", t) or re.search(r"\((<document>|/[^)]*)\)$", t)
    return m[1] if m else ""
kinds, faults, changed, lines = {}, [], [], collections.Counter()
for a, b in zip(old, new):
    assert len(b["r"]) >= 3
    for lane in a["r"]:
        if lane not in b["r"]: continue # a shorter run
        x, y = a["r"][lane], b["r"][lane]
        c = kinds.setdefault(lane.split()[0], collections.Counter()); c[x["kind"] + " -> " + y["kind"]] += 1
        if (x["kind"] == "accepted") != (y["kind"] == "accepted"): faults.append([a["id"], lane, "verdict", x, y])
        elif x["kind"] == "accepted" and x["digest"] != y["digest"]: faults.append([a["id"], lane, "digest"])
        elif x["kind"] != "accepted" and (x["kind"], x["text"]) != (y["kind"], y["text"]):
            changed.append((a["id"], lane, x, y))
            if x["kind"] == "ValueError": faults.append([a["id"], lane, "words changed", x["text"], y["text"]])
        if lane == "prepare ordinary" and y["kind"] in ("KeyError", "TypeError", "AttributeError", "IndexError"): lines[y["at"] + " | " + y["line"][:110]] += 1
for k, c in kinds.items(): print(k, json.dumps(c.most_common()))
print("faults", len(faults), json.dumps(faults[:4])[:1500])
print("changed texts", len(changed), "in documents", len({c[0] for c in changed}))
print("lines that still raise a bare error in prepare ordinary", len(lines), "cells", sum(lines.values()))
for l, n in lines.most_common(12): print("  %4d %s" % (n, l))
if ref:
    tally, shown = collections.Counter(), collections.Counter()
    for i, lane, x, y in changed:
        if lane != "prepare ordinary": continue
        e = ref[i]; at = place(y["text"]); t = e["text"]; there = reference_place(t)
        same = "evaluator accepts" if e["code"] != 2 else "same place" if at == there else "one inside the other" if there and (at.startswith(there + "/") or there.startswith(at + "/")) else "another place"
        tally[same] += 1
        if same != "same place" and shown[same] < 400:
            shown[same] += 1; print(json.dumps([same, i, what[i][:90], y["text"][:130], e["code"], t[:160]], ensure_ascii=False))
    print("against the evaluator", dict(tally))
sys.exit(bool(faults))
