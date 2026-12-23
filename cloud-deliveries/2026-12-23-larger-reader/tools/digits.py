#!/usr/bin/env python3
"""digits.py CHECKS E3RUN EVALUATOR STARTS NUMBER: the digits read, on every n-th document of STARTS, Lean beside the evaluator. CHECKS is the
folder with later.py. Also compares both answers as check 5 does. With FAULT=1 in the environment one range of Lean's is changed."""
import sys, json, random, tempfile, os, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1]); import later as L, compare as C
docs = [l for l in open(sys.argv[4]).read().split("\n") if l]
docs = random.Random(5).sample(docs, min(int(sys.argv[5]), len(docs)))
with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
    f.write("\n".join(docs) + "\n"); f.flush()
    ours = C.lean(sys.argv[2], f.name, docs, False)
with ThreadPoolExecutor(4) as p:
    theirs = list(p.map(lambda l: L.reads(sys.argv[3], l), docs))
    answers = list(p.map(lambda l: C.ask(sys.argv[3], l), docs))
if os.environ.get("FAULT"):
    for o in ours:
        for e in o.get("digits", []):
            for l in e[1:]:
                for r in l or []:
                    if r[3] == "subtract": r[2] += 1
n = collections.Counter(s for t in theirs for e in t or [] for l in e[1:] for *_, s in l or [])
bad = [json.loads(d)["start"] for d, o, t in zip(docs, ours, theirs) if o.get("digits") != t]
rest = sum(any(o[k] != a[k] for k in C.OBSERVERS) for o, a in zip(ours, answers))
print(f"{len(docs)} documents, {sum(len(t or []) for t in theirs)} events with digits: {len(bad)} documents differ in digits, {rest} in the rest", dict(n), bad[:3])
sys.exit(1 if bad or rest else 0)
