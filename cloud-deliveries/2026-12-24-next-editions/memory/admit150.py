"""Are the 150 documents of dot/0633 starts that the reader takes? Each goes to the reference evaluator under a4-pair,
without L; ending and pair paid must be those of the model. usage: python3 admit150.py MODELS EVALUATOR_BUILD DOT0633_FOLDER"""
import collections, copy, json, pathlib, subprocess, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from alive import Run
tally, bad = collections.Counter(), []
for i in range(1, 6):
    for d in json.loads((pathlib.Path(sys.argv[3]) / f"DOCS-0{i}.json").read_text()):
        m = Run(copy.deepcopy(d), 10**6).run(); e = copy.deepcopy(d); del e["grant"]["L"]; e["context"]["descriptors"]["profile"] = "a4-pair"
        b = json.dumps(e).encode()
        p = subprocess.run([sys.argv[2] + "/evaluator", e["batch"] + "/" + e["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
        if p.returncode: tally["refused"] += 1; bad.append((d["start"], p.stderr.decode()[:160])); continue
        rows = [json.loads(x) for x in p.stdout.splitlines()]; paid = [x for x in rows if x["kind"] == "private-event"][-1]["committed_pair"]
        end = rows[-1]["projection"]; same = paid == m.paid and ("result" in end) == ("result" in m.end) and ("stop" in end) == ("stop" in m.end)
        tally["same" if same else "other"] += 1
        if not same: bad.append((d["start"], paid, m.paid))
print(dict(tally)); print(*bad[:5], sep="\n")
