"""Extra, not E3: starts of profile a2-pair whose rules are shared. Compared: ending, total paid, left, per event site, visit, activation, debit, commit ordinal.
usage: python3 -B a2extra.py REPO EVALUATOR"""
import collections, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "reference-build")]
import admit, compare, deval
from run_start import run
D = compare.distinct(compare.collect(sys.argv[1], ("a2-pair",))); n = collections.Counter(); bad = []
seen = set()
for p, d in D:
    k = json.dumps({x: d.get(x) for x in ("pool", "admissions", "offered", "grant", "program", "selection")} | {"s": d["context"].get("schedule")}, sort_keys=True)
    if k in seen: n["same content under another label"] += 1; continue
    seen.add(k); code, rows, err, _ = run(sys.argv[2], d, "linked-exact")
    if code or rows[0]["kind"] == "pre-entry": n["refused by the reference"] += 1; continue
    pg = json.loads(json.dumps(d["program"]))
    for q in pg["definitions"].values():
        for o, x in q["sites"].items():
            if x[0] in ("add", "sub"): q["sites"][o] = ["prim", x[0], x[1] if len(x) == 2 else x[1:]]
    a = admit.admit(dict(d, program=pg, builtin_pool=[], context=dict(d["context"], descriptors=dict(d["context"]["descriptors"], profile="a3b-pair"))), "linked-exact")
    if a[0] != "start": n["not an E3 document: " + str(a[1])[:60]] += 1; continue
    try: r = deval.run(a[1])
    except deval.TooBig: n["capped"] += 1; continue
    ev = [r2 for r2 in rows if r2["kind"] == "private-event"]; pr = rows[-1]["projection"]
    x = [((e["definition"], e["occurrence"], e["visit"], e["activation"]), tuple(e["event_debit"]), e["terminal"].get("commit", {}).get("commit_ordinal")) for e in ev]
    y = [(e["loc"], e["debit"], e["ordinal"]) for e in r["rows"] if e["kind"] == "event"]
    end = "return" if "result" in pr else "failure" if "failure" in pr else "host" if "cause" in pr["stop"] else "cut"
    ok = x == y and end == r["end"]["end"] and tuple(pr["selected_debit"]) == r["end"]["selected_debit"] and tuple(pr["available"]) == r["end"]["selected_available"]
    n["same " + end if ok else "DIFFERENT"] += 1
    if not ok: bad.append((p, d["start"], end, r["end"]["end"], next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), None)))
print("a2-pair distinct starts", len(D), dict(n)); [print("  ", b) for b in bad[:10]]
