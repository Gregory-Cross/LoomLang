"""usage: check_five.py REF   Frozen predictions against the evaluator under both observers, field by field; then planted faults."""
import json, os, sys, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../shared")
import ref, starts, model
for l in open(H + "/FROZEN.txt").read().splitlines()[1:]:
    q, n = l.split(); assert hashlib.sha256(open(H + "/" + n, "rb").read()).hexdigest() == q, n
P = json.load(open(H + "/predictions.json")); got = {}
for d in starts.five():
    for o in ("ordinary", "linked-exact"):
        e, out, err = ref.run(sys.argv[1], d, o); r = model.reduce(ref.records(out), o != "ordinary"); want = json.loads(json.dumps(P[d["start"]]))
        if o == "ordinary": want[-1][2] = None
        got[d["start"], o] = json.loads(json.dumps(r)); same = got[d["start"], o] == want
        print(d["start"], o, "exit", e, "records", len(r), "EQUAL" if same else "DIFFERENT", hashlib.sha256(out).hexdigest()[:16], err[:200])
        if not same:
            for a, b in zip(want, r):
                if a != json.loads(json.dumps(b)): print("  predicted", a, "\n  evaluator", b); break
for f in ("order", "free"):
    model.FAULT = f; bad = [d["start"] for d in starts.five() if json.loads(json.dumps(model.predict(d))) != got[d["start"], "linked-exact"]]
    print("planted fault", f, "is seen in", bad)
