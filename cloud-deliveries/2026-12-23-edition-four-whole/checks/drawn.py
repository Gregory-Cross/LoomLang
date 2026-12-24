"""Drawn starts judged by three: the reference evaluator, the compiled program, and the second evaluator, which was written from the page alone. Whole records and exits.
usage: LOOM_TREE=TREE LOOM_EVALUATOR=EVALUATOR LOOM_WORK=FOLDER python3 -B drawn.py SECOND VARIANT DRAWP K N FROM TO
SECOND is the folder second/writer, DRAWP the folder of drawp.py. Each start runs at exactly its price, one work below and one construction below. Observer and build mode go in turn."""
import collections, json, random, sys, time
second, variant, folder, k, n, a, b = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:8]); sys.path[:0] = [folder, second]; sys.set_int_max_str_digits(0)
import both, drawp, writer
drawp.OPS = ("mul", "divmod") * 4 + drawp.OPS; ch = dict(writer.CHOICES, variant=variant); c, rows = collections.Counter(), collections.Counter(); began = time.time()
for seed in range(a, b):
    if seed % n != k: continue
    rng = random.Random(f"edition 4 whole {seed}"); d = drawp.document(seed, rng.choice([8, 40, 100, 300]), rng.choice([3, 4, 5])); mode = both.MODES[seed // n % 2]
    full = both.evaluated(d, "ordinary", 20)
    if full[0] != 0: c[f"not drawn: evaluator's exit {full[0]}"] += 1; continue
    paid = [l for l in map(json.loads, full[1].splitlines()) if l["kind"] == "private-event" and l["debit_attempted"]]; W, C = (sum(l["event_debit"][i] for l in paid) for i in (0, 1))
    for l in paid:
        r = (l["fragments"][0] if l["fragments"] else {}).get("e4_price", {}).get("route"); rows[r] += r is not None
    try: image = both.image(d, mode)
    except ValueError as e: c["no program: " + str(e)[:50]] += 1; continue
    c["starts"] += 1
    for j, (kind, g) in enumerate((("price", dict(W=W, C=C)), ("one work below", dict(W=W-1, C=C)), ("one construction below", dict(W=W, C=C-1)))):
        if g["C"] < 0: c["pays no construction"] += 1; continue
        o = both.OBSERVERS[(seed // n + j) % 2]; e = dict(d, grant=g, start=f"{seed}-{j}"); x = both.evaluated(e, o, 60); y = both.compiled(image, e, o); z = writer.write(json.dumps(e, ensure_ascii=False), o, ch)[:2]
        end = json.loads(x[1].splitlines()[-1])["projection"] if x[0] == 0 else {}; stop = end.get("stop", {}).get("axis"); assert stop == (None, "work", "construction")[j], (seed, kind, stop)
        w = both.difference(x, y); t = x[1] if isinstance(x[1], str) else x[1].decode()
        c[("equal, three: " if not w and z == (x[0], t) else "DIFFERENT, compiled: " if w else "DIFFERENT, second: ") + kind] += 1
        if w or z != (x[0], t): print(seed, kind, o, str(w)[:300], flush=True)
print("TOTAL", json.dumps(dict(counts=dict(sorted(c.items())), rows=dict(sorted((k, v) for k, v in rows.items() if k)), seconds=round(time.time()-began)))); sys.exit(any("DIFF" in x for x in c))
