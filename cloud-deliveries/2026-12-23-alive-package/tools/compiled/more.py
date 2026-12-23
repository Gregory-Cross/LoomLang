"""Nested sharing; and changed lifetimes that today's records don't show."""
import sys, collections; sys.path.insert(0, "tools")
import proto as p
from proto import *
def as4(d4, W=450):
    return {**d4, 'grant': {'W': W, 'C': 10**5}, 'context': {**d4['context'], 'descriptors': {**d4['context']['descriptors'], 'profile': 'a4-pair'}}}
x = ('x', 'x'); T = ('twice', 'add', ('call', 'f', [x])); d4 = document({'main': (['x'], ('twice', 'add', T)), 'f': (['y'], ('x', 'y'))}, 3, dict(W=9999, C=9999, L=9999), 'a4-live', None)
d = as4(d4, 9999); g = run(image(d), d); defs, nodes, _ = calls.lowered(raw(d)); print("nested sharing, kept:", [c[3] - 1 for i, c in zip(g['nodes'], g['checks']) if nodes[i].op == 'call'], "nodes of main.f-call:", [i for i, n in enumerate(nodes) if n.op == 'call'], g['checks'] == count(d4).checks)
LAZY = [("static bool drop(run *r,block *b) {\n    bool released=true;", "static bool a_done;\nstatic bool drop(run *r,block *b) {\n    bool released=release_slots(r);"),
        ("if (!--b->refs) { died(r,b); released=release_slots(r); }", "if (!--b->refs) { died(r,b); if (a_done || r->stop!=PAID || r->closing) released=release_slots(r); }"),
        ("    *r->result=*src; t->holder=r->result;", "    a_done=true; *r->result=*src; t->holder=r->result;")]
T = collections.Counter()
for seed in range(1000, 1000 + int(sys.argv[1])):
    defs, x = draw(seed); d4 = document(defs, x, {'W': 1500, 'C': 10**5, 'L': 10**5}, 'a4-live', None); d = as4(d4, 1500)
    try: units, _ = a1_bundle.bundle(raw(d), "production", None, 0)
    except ValueError: continue
    out = []
    for lazy in (0, 1):
        u = dict(units)
        if lazy:
            t = u["m1_runtime.c"].decode()
            for a, b in LAZY: t = sub(t, a, b)
            u["m1_runtime.c"] = t.encode()
        o = Path(tempfile.mkdtemp(dir=OBJ)) / "x"; subprocess.run(["gcc", *[str(obj(u, n)) for n in sorted(u) if n.endswith(".c")], str(shim()), "-o", str(o)], check=True)
        g = run(o, d); out.append((g['code'], g['out'], g['live'])); o.unlink(); o.parent.rmdir()
    T['programs'] += 1; T['same stdout'] += out[0][:2] == out[1][:2]; T['same live record'] += out[0][2] == out[1][2]
    if out[0][2] != out[1][2]: T[str({k: (v, out[1][2].get(k)) for k, v in out[0][2].items() if out[1][2].get(k) != v})[:160]] += 1
    # the same plant under the meter: does the new comparison see it?
    m = edited(units)["m1_runtime.c"].decode(); u = edited(units)
    for a, b in LAZY: m = sub(m, a, b)
    u["m1_runtime.c"] = m.encode(); o = Path(tempfile.mkdtemp(dir=OBJ)) / "x"; subprocess.run(["gcc", *[str(obj(u, n)) for n in sorted(u) if n.endswith(".c")], str(shim()), "-o", str(o)], check=True)
    g = run(o, d); c = count(d4).checks; T['meter differs'] += g['checks'] != c[:len(g['checks'])]
for k, v in T.most_common(12): print(v, k)
