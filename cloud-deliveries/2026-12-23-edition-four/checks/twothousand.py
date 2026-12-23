"""twothousand.py K N FROM TO : drawn programs of a4-pair, compiled against evaluated, on Linux. Seeds K mod N of FROM..TO-1.
Five runs for each program: the full grant, one that ends inside for work, one for construction, and a stop from outside at a drawn paid event before the quote or at hold, and one after commit.
Observer and build mode go in turn. drawp.py is the drawing of the tree's second reader, with seeds that nobody used before; stops are ours."""
import collections, copy, json, os, random, sys, time
sys.path[:0] = [os.environ["LOOM_CHECKS"], os.path.dirname(os.path.abspath(__file__))]; sys.set_int_max_str_digits(0)
import both, drawp
k, n, a, b = map(int, sys.argv[1:5]); c = collections.Counter(); ops = collections.Counter(); rows = collections.Counter(); began = time.time()
for seed in range(a, b):
    if seed % n != k: continue
    rng = random.Random(-seed); d = drawp.document(seed, rng.choice([40, 100, 300, 1000]), rng.choice([3, 4, 5])); mode = both.MODES[seed // n % 2]; o = lambda j: both.OBSERVERS[(seed // n + j) % 2]
    full = both.evaluated(d, "ordinary", 10)
    if full[0] != 0: c["not run: evaluator " + str(full[0])] += 1; continue
    L = [json.loads(l) for l in full[1].splitlines()]; E = [l for l in L if l["kind"] == "private-event" and l["debit_attempted"]]; spent = [sum(l["event_debit"][i] for l in E) for i in (0, 1)]
    for l in E:
        ops[l["event"]] += 1; q = l["fragments"][0].get("e4_price", {}); rows[q.get("route", "-")] += 1
    try: im = both.image(d, mode)
    except ValueError as e: c["no image: " + str(e)[:60]] += 1; continue
    c["programs"] += 1; runs = [("result", d)]
    runs.append(("work", dict(d, grant=dict(W=rng.randrange(spent[0]), C=10 ** 12)))); runs.append(("construction", dict(d, grant=dict(W=10 ** 12, C=rng.randrange(spent[1])))) if spent[1] else ("result", d))
    seven = [l for l in E if l["event"] in drawp.SEVEN] or E
    for after in (rng.choice(["before-quote", "hold"]), "commit"):
        x = rng.choice(seven); runs.append((after, dict(d, context=dict(d["context"], schedule=dict(selection=[x["definition"], x["occurrence"], x["visit"]], after=after, cause="operator")))))
    for j, (kind, e) in enumerate(runs):
        x, y = both.evaluated(e, o(j), 60), both.compiled(im, e, o(j)); w = both.difference(x, y)
        last = json.loads(x[1].splitlines()[-1]).get("projection", {}) if x[0] == 0 else {}
        end = "refused" if x[0] == 2 else "result" if "result" in last else "failure" if "failure" in last else last.get("stop", {}).get("axis", "stop from outside")
        if w and y[0] == 3 and x[1].startswith(y[1]) or "time" in (x[0], y[0]): c["incomplete"] += 1; print(seed, kind, "incomplete", y[2][:120], flush=True)
        elif w: c["DIFFERENT"] += 1; print(seed, kind, o(j), "DIFFERENT", w[:300], flush=True)
        else: c["equal, %s: %s" % (kind, end)] += 1
print("TOTAL", json.dumps(dict(counts=dict(c), ops=dict(ops), rows=dict(rows), seconds=round(time.time() - began))))
