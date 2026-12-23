"""fuzz.py FROM TO : drawn programs, compiled against the evaluator, both observers, on a full grant and on two grants that end inside.
The mode (production, development) alternates. Uses both.py of the earlier review for the build only."""
import time, collections, json, random, sys, copy
sys.path.insert(0, __import__("os").environ["LOOM_CHECKS"]); sys.set_int_max_str_digits(0)
import both, draw
a, b = int(sys.argv[1]), int(sys.argv[2]); count = collections.Counter(); ops = collections.Counter(); widest = 0
for seed in range(a, b):
    d = draw.document(seed); rng = random.Random(-seed); mode = both.MODES[seed % 2]
    began = time.time(); full = both.evaluated(d, "ordinary", 12); slow = time.time() - began > 1
    if full[0] == "time": count["evaluator slower than 12 s"] += 1; continue
    if full[0] != 0: count["evaluator exit %s" % full[0]] += 1; print(seed, "evaluator", full[0], full[2][:150], flush=True)
    last = json.loads(full[1].splitlines()[-1]) if full[0] == 0 else None
    spent = [0, 0]
    for line in full[1].splitlines():
        r = json.loads(line)
        if r["kind"] == "private-event" and r["phase"] == "Commit":
            f = r["fragments"][-1].get("publication", {}); wrong = "wrong-kind" in line.decode()
            ops[r["event"] + (" wrong" if wrong else "")] += 1; spent = [int(x) + int(y) for x, y in zip(spent, r["event_debit"])]
            if "binary_digits" in f: widest = max(widest, len(f["binary_digits"]))
            for n in f.get("natural_stages", ()): widest = max(widest, len(n["binary_digits"]))
        else: ops[r["kind"]] += 1
    try: im = both.image(d, mode)
    except ValueError as e: count["no image" if full[0] == 0 else "refused by both"] += 1; print(seed, "no image", e, flush=True); continue
    for k, grant in enumerate((d["grant"], dict(W=rng.randrange(spent[0] + 1), C=10 ** 12), dict(W=10 ** 12, C=rng.randrange(spent[1] + 1)))[:1 if slow else 3]):
        e = dict(copy.copy(d), grant=grant)
        for o in both.OBSERVERS:
            x = both.evaluated(e, o, 60) if (k, o) != (0, "ordinary") else full; y = both.compiled(im, e, o); w = both.difference(x, y)
            if w and y[0] == 3 and x[1].startswith(y[1]) or "time" in (x[0], y[0]): count["incomplete"] += 1; print(seed, k, o, "incomplete", y[2][:150] or (x[0], y[0]), flush=True)
            elif w: count["DIFFERENT"] += 1; print(seed, k, o, "DIFFERENT", w[:400], flush=True)
            else: count["equal " + ("result", "work", "construction")[k]] += 1
print("TOTAL", a, b, json.dumps(dict(count)), "widest", widest, json.dumps(dict(ops)))
