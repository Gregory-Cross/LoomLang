"""drawn2.py EVALUATOR SECOND DRAWP K N FROM TO : drawn starts, the reference evaluator and the two second evaluators (writer.py, ev4.py in the folder above it), written from the page alone. Whole records and exits,
at exactly the price, one work below and one construction below, observers in turn. One start in eight gets a definition by rules without parameters, one in eight a left shift of zero."""
import collections, json, random, subprocess, sys, time
ev, second, folder, k, n, a, b = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:8]); sys.dont_write_bytecode = True; sys.path[:0] = [folder, second, second + "/writer"]; sys.set_int_max_str_digits(0)
import drawp, ev4, writer
drawp.OPS = ("mul", "divmod") * 4 + drawp.OPS; ch = dict(writer.CHOICES, variant="c12"); ev4.use("c12"); c, rows = collections.Counter(), collections.Counter(); t0 = time.time()
def ref(d, o):
    t = json.dumps(d, ensure_ascii=False); x = t.encode() + b"\n"; p = subprocess.run([ev, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(x))], input=x, capture_output=True, timeout=60); return t, p.returncode, p.stdout.decode()
for seed in range(a, b):
    if seed % n != k: continue
    rng = random.Random(f"edition 4 last {seed}"); d = drawp.document(seed, rng.choice([8, 40, 100, 300]), rng.choice([3, 4, 5])); D = d["program"]["definitions"]; lab = next(iter(d["pool"]))
    if seed // n % 8 == 0: D["plain"] = {"parameters": [], "rules": [{"patterns": [], "body": "z%d" % i} for i in range(rng.choice([1, 1, 2]))], "sites": {"z%d" % i: ["literal", lab] for i in range(2)}}; D["plain"]["sites"] = {r["body"]: ["literal", lab] for r in D["plain"]["rules"]}; c["with a head without patterns"] += 1
    if seed // n % 8 == 1:
        m = D[d["program"]["entry"]]; z = next((l for l, v in d["pool"].items() if v == 0), None)
        if z is None: z = "zz"; d["pool"][z] = 0
        m["sites"].update(q0=["tuple", ["q1", m["root"]]], q1=["prim", "shl", ["q2", "q3"]], q2=["literal", z], q3=["literal", rng.choice([l for l, v in d["pool"].items() if type(v) is int])]); m["root"] = "q0"; c["with 0 shifted left"] += 1
    _, e, t = ref(dict(d, grant=dict(W=10**60, C=10**60)), "ordinary")
    if e: c[f"not drawn: exit {e}"] += 1; continue
    paid = [l for l in map(json.loads, t.splitlines()) if l["kind"] == "private-event" and l["debit_attempted"]]; W, C = (sum(l["event_debit"][i] for l in paid) for i in (0, 1)); c["starts"] += 1
    for l in paid:
        r = (l["fragments"][0] if l["fragments"] else {}).get("e4_price", {}).get("route"); rows[r] += r is not None
    for j, (kind, g) in enumerate((("price", (W, C)), ("one work below", (W-1, C)), ("one construction below", (W, C-1)))):
        if min(g) < 0: c["pays no construction"] += 1; continue
        o = ("ordinary", "linked-exact")[(seed // n + j) % 2]; x = dict(d, grant=dict(W=g[0], C=g[1]), start=f"{seed}-{j}"); t, *r = ref(x, o); stop = json.loads(r[1].splitlines()[-1])["projection"].get("stop", {}).get("axis") if r[0] == 0 else "?"
        assert stop == (None, "work", "construction")[j], (seed, kind, stop)
        for who, s in (("writer", list(writer.write(t, o, ch)[:2])), ("ev4", list(ev4.judge(t, o)))):
            c[f"{'equal' if s == r else 'DIFFERENT'}, {who}: {kind}"] += 1
            if s != r: print(seed, kind, o, who, s[0], r[0], flush=True)
print("TOTAL", json.dumps(dict(counts=dict(sorted(c.items())), rows=dict(sorted(rows.items(), key=str)), seconds=round(time.time()-t0)))); sys.exit(any("DIFF" in x for x in c))
