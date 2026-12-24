"""My own 200-digit Proth prime, checked by program 16 on both sides, four runs of the pair and then each alone. usage: p200.py TREE EVALUATOR AGAIN_FOLDER OUT"""
import sys, json, random, math, pathlib, time
tree, ev, tools, out = sys.argv[1:]; sys.path[:0] = [tools, tree + "/examples"]; import again, run as shelf
R = random.Random(2412); out = pathlib.Path(out); out.mkdir()
def strong(n, a):
    d, s = n-1, 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, n)
    return x in (1, n-1) or any((x := x*x % n) == n-1 for _ in range(s-1))
D = 200; kb = 90; e = math.ceil(D*math.log2(10)) - kb
while True:
    k = R.getrandbits(kb) | 1 | 1 << (kb-1); n = k*2**e + 1
    if len(str(n)) == D and pow(3, n-1, n) == 1 and all(strong(n, a) for a in (2,5,7,11,13,17)): break
a = next(a for a in range(2, 999) if pow(a, (n-1)//2, n) == n-1)
doc, _, _ = shelf.make_start(json.loads(pathlib.Path(tree, "examples/16-proth-prime/program.json").read_text()), "value", dict(data=[n, k, e, a], grant=dict(W=1, C=1)), "a4-pair")
doc["grant"] = dict(W=10**15, C=10**15); p = out/"start.json"; p.write_bytes(shelf.raw(doc)); print("n =", n)
print({x: y for x, y in again.build(tree, p, out/"b").items() if x in ("emit_s", "gcc_s")}, flush=True)
r = again.compare(out/"b/program", tree, ev, p, "ordinary"); print(r["verdict"], {k: r["compiled"][k] for k in ("bytes", "lines", "sha256", "last", "closed")}, "evaluator in the pair", r["evaluator"]["wall_s"], "s", flush=True)
for i in range(3): print("compiled alone, to a pipe:", again.one("compiled", out/"b/program", tree, p, "ordinary", "count")["wall_s"], "s", flush=True)
print("evaluator alone, to a pipe:", again.one("evaluator", ev, tree, p, "ordinary", "count")["wall_s"], "s")
