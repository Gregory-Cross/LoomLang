"""Every rebuilt document of 0305 on the reference evaluator, both observers: its bytes against the recorded digests, and the forms its records show.
python3 -B replay_evaluator.py DOCS.jsonl LOGS REF REACH.tsv [plant]"""
import collections, concurrent.futures as cf, hashlib, json, sys
from documents import evaluate
import forms
def main():
    docs, logs, ref, out = sys.argv[1:5]; plant = len(sys.argv) > 5; want = {}
    for f in ("normal-results--runs.jsonl", "normal-batch-results--runs.jsonl"):
        for l in open(logs + "/" + f): r = json.loads(l); want[r["n"], r["v"], r["o"]] = r
    def one(job):
        n, v, text, o = job; r = want[n, v, o]; code, stream, err = evaluate(ref, text.encode(), o)
        if plant: stream = stream.replace(b'"visit":1', b'"visit":2', 1)
        same = code == r["ref"]["code"] and hashlib.sha256(stream).hexdigest() == r["ref_hash"] and len(stream) == r["bytes"][1]
        if code: return (n, v, o, "refused: " + err.split(" at ")[0].strip(), same or (code == 2 and stream == b"" and r["classification"] == "tool-failure"), set())
        rec = [json.loads(l) for l in stream.splitlines()]; p = rec[-1]["projection"]
        end = "return" if "result" in p else "cut " + p["stop"]["axis"] if "axis" in p["stop"] else "stop"
        return n, v, o, end, same, forms.forms(json.loads(text), rec, o)
    jobs = [(*json.loads(l), o) for l in open(docs) for o in ("ordinary", "linked-exact")]
    ends, runs, programs = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    with cf.ThreadPoolExecutor(2) as pool:
        for n, v, o, end, same, got in pool.map(one, jobs):
            ends[end, "as recorded" if same else "DIFFERENT"] += 1
            for g in got: runs[g] += 1; programs[g].add(n)
    for k, c in sorted(ends.items()): print(c, *k)
    if plant: return
    with open(out, "w", encoding="utf-8") as f:
        f.write("form\truns\tprograms\n")
        for g in forms.ALL: f.write("%s\t%d\t%d\n" % (g, runs[g], len(programs[g])))
    print("forms", len(forms.ALL), "never reached", sum(not runs[g] for g in forms.ALL))
main()
