"""sum.py FILE... : what the lines of run.py say, counted."""
import collections, json, sys
C, bad, n, runs = collections.Counter(), [], 0, 0; T = collections.Counter()
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l); n += 1
        if "bad" in r: bad.append((r["k"], r["bad"])); continue
        for o in ("ordinary", "linked-exact"):
            x = r[o]; runs += 1; T["lines"] += x["lines"]; T["bytes"] += x["bytes"]
            if x["wrong"]: bad.append((r["k"], o, x["wrong"][:300]))
            C[r["kind"], x["end"]] += 1; C["all", x["end"]] += 1
            f_ = x["end"] == "failure"
            for name, there in (("failure after a division by zero", f_ and x["zero"]), ("failure with bindings thrown away", f_ and x["discarded"]), ("failure with open operands", f_ and x["pending"]),
                                ("failure after 3 or more searches", f_ and len(x["searches"]) > 2), ("shift refused or certified before the call", x["last"][0] in ("shl", "shr") and x["last"][1] in ("WorkCheck", "ConstructionCheck")),
                                ("of these certified", x["certified"]), ("call refused, no head tried", "unreached" in x["searches"]), ("stopped by the schedule", x["end"] == "stop timer"),
                                *(("a head refused: " + y, y in x["reasons"]) for y in ("non-case", "different-tag", "non-empty-payload"))):
                T[name] += bool(there)
print("programs", n, "runs", runs, "wrong", len(bad)); print(*bad[:12], sep="\n")
for k in sorted(C, key=str): print(*k, C[k])
for k, v in T.items(): print(k, v)
