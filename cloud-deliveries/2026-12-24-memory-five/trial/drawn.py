"""Drawn starts, by gen.py of claude/cloud-2026-12-24-memory-page (its draw(), not its grants()). usage: drawn.py GEN.py HOW_MANY > starts.jsonl
One in six gets a stop, one in six little work or construction; trial.py picks L."""
import json, random, runpy, sys
draw = runpy.run_path(sys.argv[1])["draw"]
for i in range(int(sys.argv[2])):
    d, _ = draw(i, 224000000); r = random.Random(i); g = d["grant"]; del g["L"]; d["context"]["descriptors"]["profile"] = "a4-pair"; u = r.random()
    if u < .08: g["W"] = r.randrange(1, 1500)
    elif u < .16: g["C"] = r.randrange(0, 60)
    elif u < .32:
        n, f = r.choice(list(d["program"]["definitions"].items())); s = [k for k, e in f["sites"].items() if e[0] not in ("let", "case_of")]
        if s: d["context"]["schedule"] = {"selection": [n, r.choice(s), r.choice([1, 1, 1, 2, 3])], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "s"}
    print(json.dumps(d))
