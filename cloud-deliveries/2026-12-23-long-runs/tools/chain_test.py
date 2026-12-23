"""chain_test.py N... : the sum of a chain of N entries (rule 5), whose pool lies N deep. Built here entry by entry, since Pool.put calls itself."""
import random, sys
import long_programs as Q, rig, rules
for n in map(int, sys.argv[1:]):
    d = Q.start("chain-%d" % n, rules.CHAIN, (("case", "option", 2, 0, ()), 0))
    t = [random.Random(n + i).randrange(3, 1024) for i in range(n)]
    pool = d["pool"]
    label = {0: "zero", 1: "one", 2: "two"}
    for v in t:
        if v not in label:
            label[v] = "n%d" % v; pool[label[v]] = v
    last = next(k for k, v in pool.items() if v == ["case", "option", 2, 0, "empty"])
    for i, v in enumerate(reversed(t)):
        pool["p%d" % i] = ["tuple", [label[v], last]]; pool["c%d" % i] = ["case", "option", 2, 1, "p%d" % i]; last = "c%d" % i
    pool["sum"] = sum(t); pool["input"] = ["tuple", [last, "sum"]]
    d["admissions"] = {"input": "input"}
    b = Q.raw(d)
    e, c = rig.evaluator(b), rig.compiled(rig.image(b), b)
    print(n, "start", len(b), [{k: r[k] for k in ("exit", "cpu", "rss", "lines", "err")} for r in (e, c)], "equal", e["sha256"] == c["sha256"], b'truth.1(' in e["tail"][-900:])
