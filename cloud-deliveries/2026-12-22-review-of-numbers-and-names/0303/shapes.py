"""Every pair (and, for check, every quadruple) over a small set of proper and wrong shapes: reference evaluator against the shape model.
Lists the wrong-shape calls that get an answer made of proper integers, an order, a natural or an acceptance.
Run: python3 -B shapes.py REF PROGRAM.json [plant]"""
import itertools, json, sys
from collections import Counter
from lib import *
REF, prog = sys.argv[1], json.load(open(sys.argv[2])); plant = len(sys.argv) > 3
V = [Z(0), Z(2), Z(-1), Z(-3), P(E), N(E), P(Z(5)), 4, NONE]; Q = [Z(0), Z(2), Z(-1), Z(-3), P(E), N(E), 4, NONE]
name = {P(E): "P(bad)", N(E): "N(bad)", P(Z(5)): "P(P(5))", 4: "natural 4", NONE: "none"}; name.update({Z(z): str(z) for z in (0, 2, -1, -3)})
total, diff, found = Counter(), 0, []
for op in OPS:
    for a in ([(v,) for v in V] if op in ("fromnat", "neg", "size") else itertools.product(Q, repeat=4) if op == "check" else itertools.product(V, repeat=2)):
        r = reference(REF, document(prog, call(op, a))); v = model(op, a)
        if plant and op == "check" and a == (Z(-3), Z(-1), P(E), Z(0)): v = 0
        diff += r[0] != text(v); ok = nat(a[0]) if op == "fromnat" else all(map(proper, a)); total[op, "proper" if ok else "wrong"] += 1
        plausible = proper(v) or nat(v) or (not nat(v) and (v[0] == "t" and all(map(proper, v[1])) or v[1] == "order"))
        if not ok and plausible and not (op == "check" and v == 0): found.append((op, a, v))
        if op == "check": total[("check", "proper" if ok else "wrong", "gives", text(v))] += 1
for k, c in sorted(total.items()): print(*k, c)
print("runs that differ from the model:", diff); print("wrong shapes with a plausible answer (a refusal 0 of check is not listed):")
for op in OPS:
    L = ["(%s) = %s" % (", ".join(name[x] for x in a), text(v)) for o, a, v in found if o == op]
    if L: print(op, len(L), "of them:", "; ".join(L))
