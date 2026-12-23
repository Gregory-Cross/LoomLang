"""python3 second_set.py EDGE.jsonl THIN.jsonl OUT.json    starts for the plants that the first set left silent.
40 with wide case numbers, 40 with little grant, 12 with an analysis as an operand in a rule that no run can choose, 8 whose rules may all fail."""
import copy, json, sys
import gen, candidates, mutants

rows = lambda p: [json.loads(x) for x in open(p)]
wide = sorted((r for r in rows(sys.argv[1]) if not r["faults"] and "facts" in r and r["facts"]["events"] < 130), key=lambda r: -r["facts"].get("tag of a wide number", 0))[:40]
thin = sorted((r for r in rows(sys.argv[2]) if not r["faults"] and "facts" in r), key=lambda r: -r["facts"].get("search unreached", 0))[:40]
out = [gen.start(r["seed"], "edge") for r in wide] + [gen.start(r["seed"], "thin") for r in thin]
seed = 0
while len(out) < 92:  # a rule after the head of variables, with a body that B14 would refuse if it were live
    d = gen.start(seed, "plain"); seed += 1
    P = d["program"]["definitions"]
    called = {x[1] for f in P.values() for x in f["sites"].values() if x[0] == "call"}
    for n, f in P.items():
        if "rules" in f and f["parameters"] and n in called and all(p[0] == "var" for p in f["rules"][-1]["patterns"]):
            some = next(iter(d["pool"]))
            f["rules"].append(dict(patterns=[["var", f"u{i}"] for i in range(len(f["parameters"]))], body="dead0"))
            f["sites"].update(dead0=["length", "dead1"], dead1=["case_of", "dead2", "option", [], "dead3"], dead2=["literal", some], dead3=["literal", some])
            out.append(d)
            break
while len(out) < 100:
    d = gen.start(seed, "plain"); seed += 1
    for n, f in d["program"]["definitions"].items():
        if "rules" in f and len(f["parameters"]) > 1:
            for r in f["rules"]:
                if r["patterns"][1][0] == "var" and all(p[0] == "var" for p in r["patterns"]):
                    r["patterns"][1] = ["con", "option", 1, [r["patterns"][1]]]
            out.append(d)
            break
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False)
