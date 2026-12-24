"""Drawn programs of a4-pair: the compiled program against the evaluator, byte for byte, with budgets at the price and one below.
usage: LOOM_TREE=TREE LOOM_EVALUATOR=EVALUATOR LOOM_WORK=FOLDER python3 -B drawn.py HARNESS DRAWP K N FROM TO [SAVE]
HARNESS is `checks` of claude/cloud-2026-12-23-review-of-compiled-seven (both.py, shim), DRAWP the folder of drawp.py (`checks` of the draft's delivery).
Seven runs a program: enough; exactly the price; one work less; one construction less; stops from outside before the quote, at hold, after commit.
Observer and build mode go in turn. SAVE: writes the starts there, one a line, for the second evaluator."""
import collections, json, random, sys, time
harness, folder, k, n, a, b = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); sys.path[:0] = [harness, folder]; sys.set_int_max_str_digits(0)
import both, drawp
drawp.OPS = ("mul", "divmod") * 4 + drawp.OPS          # products and divisions more often
save = open(sys.argv[7], "a", encoding="utf-8") if len(sys.argv) > 7 else None
c, rows = collections.Counter(), collections.Counter(); began = time.time()
for seed in range(a, b):
    if seed % n != k: continue
    rng = random.Random(f"division price {seed}"); d = drawp.document(seed, rng.choice([8, 40, 100, 300]), rng.choice([3, 4, 5])); mode = both.MODES[seed // n % 2]
    full = both.evaluated(d, "ordinary", 10)
    if full[0] != 0: c[f"no program: evaluator's exit {full[0]}"] += 1; continue
    lines = [json.loads(l) for l in full[1].splitlines()]; paid = [l for l in lines if l["kind"] == "private-event" and l["debit_attempted"]]
    total = [sum(l["event_debit"][i] for l in paid) for i in (0, 1)]
    for l in paid:
        f = l["fragments"][0] if l["fragments"] else {}; r = f.get("e4_price", {}).get("route")
        if r: rows[r] += 1
    try: image = both.image(d, mode)
    except ValueError as e: c["no program: " + str(e)[:50]] += 1; continue
    c["programs"] += 1; grant = lambda w, x: dict(d, grant=dict(W=w, C=x)); W, C = total
    runs = [("enough", d), ("exact", grant(W, C)), ("work one less", grant(W-1, C)), ("construction one less", grant(W, C-1) if C else grant(W+1, 0))]
    aim = [l for l in paid if l["event"] in ("mul", "divmod")] or paid
    for after in ("before-quote", "hold", "commit"):
        x = rng.choice(aim); runs.append((after, dict(d, context=dict(d["context"], schedule=dict(selection=[x["definition"], x["occurrence"], x["visit"]], after=after, cause="operator")))))
    for j, (kind, e) in enumerate(runs):
        o = both.OBSERVERS[(seed // n + j) % 2]; e = dict(e, start=f"{seed}-{j}"); x = both.evaluated(e, o, 60)
        if save: save.write(json.dumps(e, ensure_ascii=False, sort_keys=True, separators=(",", ":"))+"\n")
        y = both.compiled(image, e, o); w = both.difference(x, y); end = json.loads(x[1].splitlines()[-1])["projection"] if x[0] == 0 else {}
        if kind == "exact": assert "stop" not in end, seed
        if kind == "work one less": assert end["stop"]["axis"] == "work", seed
        if y[0] == 3 and x[1].startswith(y[1]) or "time" in (x[0], y[0]): c["incomplete"] += 1; print(seed, kind, "incomplete", y[2][:100])
        elif w: c["DIFFERENT"] += 1; print(seed, kind, o, "DIFFERENT", w[:300], flush=True)
        else: c["equal: " + kind] += 1
print("TOTAL", json.dumps(dict(counts=dict(sorted(c.items())), rows=dict(sorted(rows.items())), seconds=round(time.time()-began)))); sys.exit(bool(c["DIFFERENT"]))
