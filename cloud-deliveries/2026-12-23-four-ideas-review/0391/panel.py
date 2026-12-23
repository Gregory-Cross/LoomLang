"""The study's own examples, refusals, stress sizes and two counts of RECORDS.md, done again.
Usage: panel.py EVALUATOR STUDY_DIR"""
import json, sys
import own, real, work_free as wf
D = sys.argv[2]
ex = json.load(open(D + "EXAMPLES.json")); bad = 0
for e in ex:
    st = {i: tuple(v) for i, v in enumerate(e["memory_nodes"])}
    b = own.table(st, e["roots"]); t = own.read(b)
    bad += b.decode() != e["wire"] or own.printed(*t) != e["long"] or len(b) != e["bytes"]
w = ex[4]["wire"].replace('["n","1"],["n","2"]', '["n","2"],["n","1"]')
try: own.read(w.encode()); print("planted example with swapped rows NOT caught" if w == ex[4]["wire"] else "planted: swapped leaves read as another value,", "caught" if own.printed(*own.read(w.encode())) != ex[4]["long"] else "NOT caught")
except own.Refused: print("planted: swapped leaves caught")
print("examples:", len(ex), "wrong:", bad)
rj = json.load(open(D + "REFUSALS.json")); acc = 0
for r in rj:
    try: own.read(bytes.fromhex(r["wire_hex"])); acc += 1
    except own.Refused: pass
print("refusals:", len(rj), "accepted by own reader:", acc)
for f, (st, rs) in wf.families().items():
    x = json.load(open(D + f + ".json")); b = own.table(st, rs)
    print(f, len(b), "=" if (len(b), len(own.read(b)[1])) == (x["wire_bytes"], x["rows"]) else "DIFFERS", x["wire_bytes"])
def lines(doc):
    p = real.subprocess.run([real.EV, "R/" + doc["start"], "ordinary", "program-stdin", str(len(r := json.dumps(doc, separators=(",", ":")).encode()))], input=r, capture_output=True)
    return [json.loads(l) for l in p.stdout.splitlines()]
for k in (5, 20):
    doc = real.start("args%d" % k, {"r": ["call", "f", ["a%d" % i for i in range(k)]], **{"a%d" % i: ["local", "d.p"] for i in range(k)}}, {}, extra={"f": {"parameters": ["q%d" % i for i in range(k)], "root": "b", "sites": {"b": real.lit("z")}}}.items())
    n = sum(len(f["completed"]) for l in lines(doc) if l["kind"] == "private-event" for f in l["pending_arguments"])
    print("call of %d arguments: %d earlier arguments written while waiting; k(k-1)/2 = %d" % (k, n, k * (k - 1) // 2))
for k in (1, 30):
    doc = real.start("rules%d" % k, {"r": ["call", "f", ["a"]], "a": ["local", "d.p"]}, {}, extra={"f": {"parameters": ["q"], "rules": [{"patterns": [["con", "order", i % 3, []]], "body": "b%d" % i} for i in range(k)] + [{"patterns": [["var", "x"]], "body": "c"}], "sites": {"c": real.lit("z"), **{"b%d" % i: real.lit("z") for i in range(k)}}}}.items())
    ls = lines(doc); paid = [l["committed_pair"] for l in ls if l["kind"] == "private-event"][-1]
    print("%d heads that fail: paid %s, rejected entries %d" % (k, paid, sum(len(l.get("rejected", [])) for l in ls)))
