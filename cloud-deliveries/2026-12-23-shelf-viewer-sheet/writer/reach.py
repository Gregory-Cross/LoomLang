"""reach.py PATCHEDTREE CASES RESULT(level all): how often a user of a1_bundle, which emits before it prepares, meets the new words."""
import collections, json, sys
sys.path.insert(0, sys.argv[1] + "/compiler/m2/machine")
import a1_emit
BARE = {"KeyError", "TypeError", "AttributeError", "IndexError"}
n, lines = collections.Counter(), {"prepare": set(), "emit": set()}
for c, r in zip(open(sys.argv[2], encoding="utf-8"), open(sys.argv[3])):
    c, r = json.loads(c), json.loads(r)["r"]
    p, e = r["prepare ordinary"], r["emit production"]
    if p["kind"] in BARE: lines["prepare"].add((p["at"], p["line"]))
    if p.get("text", "").startswith("Prepare "): n["prepare has new words; emit before it: " + (e["kind"] if e["kind"] in ("accepted", "ValueError") else "bare")] += 1
    if e["kind"] in BARE:
        lines["emit"].add((e["at"], e["line"]))
        try: a1_emit._outer_problem(a1_emit.decode(c["doc"].encode())); n["emit bare, no outer fault"] += 1
        except ValueError: n["emit bare, the same check would name a fault"] += 1
print(json.dumps(n, indent=1)); print({k: len(v) for k, v in lines.items()})
