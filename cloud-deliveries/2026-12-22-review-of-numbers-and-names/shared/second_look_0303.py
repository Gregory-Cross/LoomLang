"""Second look at 0303 by the coordinator, without the reader's lib.py: the author's own examples with other arguments put into the pool.
python3 -B second_look_0303.py REF FOLDER_WITH_EXAMPLE_FILES"""
import json, random, sys
import ref
R, F = sys.argv[1:3]
def run(op, args, pool=None):
    d = json.load(open("%s/EXAMPLE-%s.json" % (F, op))); d["grant"] = {"W": 10**12, "C": 10**12}; k = d["program"]["definitions"]
    p = dict(d["pool"]); top = p.pop(d["admissions"]["input"]); n = [0]
    p = {q: v for q, v in p.items() if q in ("zero", "one", "two", "three", "empty")}
    def put(v):
        n[0] += 1; name = "a%d" % n[0]
        if isinstance(v, int): v = v if v < 2**53 else ["natural", v.bit_length(), bin(v)[:1:-1]]
        elif v == (): return "empty"
        else: v = ["case", "zrow", 2, v[0], put(v[1])]
        old = [q for q in p if p[q] == v]
        if old: return old[0]
        p[name] = v; return name
    a = [put(x) for x in args]
    if len(a) > 1: p["args"] = ["tuple", a]; a = ["args"]
    p["input"] = [*top[:4], a[0]]; d["admissions"] = {"input": "input"}; d["pool"] = p
    x, out, err = ref.run(R, d)
    if x: return err.strip()
    L = ref.records(out); e = [r for r in L if r["kind"] == "private-event"][-1]
    return L[-1]["projection"].get("result", L[-1]["projection"]), *e["committed_pair"]
Z = lambda z: (0, z) if z >= 0 else (1, -z - 1)
BAD = (0, ())
for op, a in (("mul", (Z(0), BAD)), ("mul", (Z(0), (1, ()))), ("mul", ((1, ()), Z(0))), ("mul", (BAD, Z(0))), ("fromnat", (Z(-4),)), ("size", ((0, Z(-4)),)),
              ("cmp", (BAD, Z(-1))), ("cmp", (Z(-1), BAD)), ("div", (BAD, Z(0))), ("check", (BAD, Z(0), Z(0), BAD)), ("add", (BAD, Z(3))),
              ("mul", (Z(3), Z(2**127))), ("mul", (Z(2**127), Z(3))), ("div", (Z(-5), Z(0)))): print(op, str(a)[:60], "->", run(op, a))
t = lambda z: "zrow.%d(%d)" % Z(z)
r = random.Random(7); bad = 0
for i in range(300):
    w = r.choice((2, 5, 40)); a, b = (r.randint(-2**w, 2**w) for _ in "ab"); op = r.choice(("add", "sub", "mul", "div"))
    if op == "div":
        q, s = (0, a) if b == 0 else (lambda m: ((a - m) // b, m))(a % abs(b)); want = "⟨%s,%s⟩" % (t(q), t(s))
    else: want = t({"add": a + b, "sub": a - b, "mul": a * b}[op])
    bad += run(op, (Z(a), Z(b)))[0] != want
print("300 random proper calls, different:", bad)
print("planted (wrong sum expected):", run("add", (Z(2), Z(3)))[0] != t(6))
