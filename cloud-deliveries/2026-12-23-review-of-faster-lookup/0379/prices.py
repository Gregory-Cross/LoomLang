"""Each line of PRICE-CRIB.md against the evaluator, and what a text does not show. My own formulas, typed from the crib.
usage: S=... python3 -B prices.py [plant]   (plant: the crib's compare line without its +2m)"""
import sys, collections, json, random
from forms import *
from attack import P
import attack
plant = "plant" in sys.argv
bits = lambda n: max(1, n.bit_length())
V = {"n%d" % i: v for i, v in enumerate([0, 1, 2, 3, 4, 7, 8, 9, 255, 256, 2**32 - 1, 2**32, 2**100])}
V.update(e=["tuple", []], none=["case", "option", 2, 0, "e"], t2=["tuple", ["n2", "n1"]], t9=["tuple", ["n1"] * 9], s8=["case", "option", 2, 1, "n8"], c0=["case", "option", 2, 0, "n8"], lt=["case", "order", 3, 0, "e"])
nat = lambda l: type(V[l]) is int
h = lambda l: bits(V[l]) if nat(l) else 1
def arity(l): return len(V[l][1]) if type(V[l]) is list and V[l][0] == "tuple" else None
def crib(op, *l):
    """-> (work, construction)"""
    if op in ("add", "sub", "compare"):
        if not all(map(nat, l)): return h(l[0]) + h(l[1]) + 1, 0
        x, y = V[l[0]], V[l[1]]; a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
        if op == "add": return a + b + 3 * (m + 1) + 4 * p, bits(x + y)
        if op == "sub": return 2 * a + b + 2 * (m + 1) + 4 * p, bits(max(x - y, 0))
        return a + b + 4 + 4 * p + (2 * m if a == b and not plant else 0), 2
    if op == "tuple": return sum(map(h, l)) + len(l) + 1, len(l) + 1
    if op == "make": return h(l[0]) + 2, 2
    if op == "get":
        j = arity(l[0])
        return (2 + bits(V[l[1]]), 0) if j is not None and nat(l[1]) and V[l[1]] < j else (h(l[0]) + h(l[1]) + 1, 0)
    if op == "length":
        j = arity(l[0]); return (1 + bits(j), bits(j)) if j is not None else (h(l[0]) + 1, 0)
def width_set(op, a, b):
    m = max(a, b)
    if op == "add": return {a + 1} if a == b >= 2 else {m, m + 1}      # the crib's line
    return {1} if a < b else set(range(1, max(1, a - 1) + 1)) if a == b else set(range(1, a + 1)) if a == b + 1 else {a - 1, a}   # sub: from E3-b, the crib has none
def node(op, ks): return ["prim", op, ks] if op in ("add", "sub", "compare") else ["tuple", ks] if op == "tuple" else ["case", "option", 1, ks[0]] if op == "make" else [op, *ks]
def run(prog, grant, inp="n1", pool=None):
    d = attack.doc(prog, pool={}, inp=inp, grant=grant); d["pool"] = pool or V
    x = ref.run(REF, d)
    if x[0]: return x[0], x[2].strip()[:110], None
    L = [json.loads(q) for q in x[1].splitlines()]; return 0, [q for q in L if q["kind"] == "private-event"], L[-1].get("projection")
if __name__ == "__main__":
    C = collections.Counter(); first = {}
    def check(row, ok, what):
        C[row, "agrees" if ok else "DISAGREES"] += 1
        if not ok: first.setdefault(row, what)
    vs = list(V); r = random.Random(1); jobs = [(o, (x, y)) for o in ("add", "sub", "compare", "get") for x in vs for y in vs] + [(o, (x,)) for o in ("make", "length") for x in vs] + [("tuple", tuple(r.choice(vs) for _ in range(j))) for j in range(0, 8) for _ in range(6)]
    for op, l in jobs:
        g = P(dict({"k%d" % i: ["literal", x] for i, x in enumerate(l)}, r=node(op, ["k%d" % i for i in range(len(l))]))); w, c = crib(op, *l); n = 1 + len(l)
        st, ev, pr = run(g, (n + w, c)); ok = st == 0 and "stop" not in pr and ev[-1]["event_debit"] == [w, c] and [e["event_debit"] for e in ev[:-1]] == [[1, 0]] * n
        kind = "" if op in ("tuple", "make") else " natural/inside" if (op == "length" and arity(l[0]) is not None) or (op == "get" and w == 2 + h(l[1]) and arity(l[0])) or (op in ("add", "sub", "compare") and all(map(nat, l))) else " wrong kind/outside"
        check(op + kind + ": price, exact grant returns", ok, (l, (w, c), ev[-1]["event_debit"] if st == 0 else ev))
        st, ev, pr = run(g, (n + w - 1, 10**6)); q = ev[-1]; short = pr.get("stop") == {"axis": "work"} and q["event_debit"] == [0, 0] and q["committed_pair"] == [n, 0]
        if op in ("add", "sub") and all(map(nat, l)):
            W = width_set(op, h(l[0]), h(l[1])); D = {max(0, s - 0) for s in W}
            check(op + ": one work too few: request [w, null] iff more than one width", short and q["requested"] == [w, next(iter(W)) if len(W) == 1 else None], (l, W, q["requested"]))
            st, ev, pr = run(g, (n, 0)); q = ev[-1]; check(op + ": work and construction short: deficits", q["deficits"] == [w, next(iter(D)) if len(D) == 1 else None] and pr["stop"]["axis"] == "work", (l, q["deficits"]))
            cc = max(W); st, ev, pr = run(g, (n, cc)); q = ev[-1]; check(op + ": deficit of construction is 0 when every width fits", q["deficits"] == [w, 0], (l, q["deficits"]))
        else: check(op + ": one work too few: request is the full pair", short and q["requested"] == [w, c], (l, q["requested"]))
        if c:
            st, ev, pr = run(g, (n + w, c - 1)); q = ev[-1]; check(op + ": one construction too few: stop by construction, nothing paid", pr.get("stop") == {"axis": "construction"} and q["committed_pair"] == [n, 0] and q["deficits"] == [0, 1], (l, q["deficits"]))
    for k in sorted(C): print("%-75s %-10s %d" % (*k, C[k]))
    for k, v in first.items(): print("FIRST", k, v)
    print("\nequal content again pays in full:", [e["event_debit"] for e in run(P(dict(r=["tuple", ["a", "b"]], a=["tuple", ["x", "y"]], b=["tuple", ["z", "w"]], x=["literal", "n2"], y=["literal", "n1"], z=["literal", "n2"], w=["literal", "n1"])), (999, 99))[1]])
    ff = dict(parameters=["q"], rules=[dict(patterns=[["con", "option", 1, [["var", "x"]]]], body="a")], sites=dict(a=["local", "f.r0.x"]))
    for l in ("s8", "n8"):
        st, ev, pr = run(P(dict(r=["call", "f", ["v"]], v=["literal", l]), f=ff), (99, 99)); print("call of a ruled definition with", l, "->", list(pr), "events", [(e["site"], e["event_debit"]) for e in ev])
    for t, s in (("direct", dict(r=["length", "c"], c=["case_of", "a", "option", [], "z"], a=["literal", "s8"], z=["literal", "e"])), ("through a let", dict(r=["length", "l"], l=["let", "i", "c"], i=["literal", "n1"], c=["case_of", "a", "option", [], "z"], a=["literal", "s8"], z=["literal", "e"]))):
        print("analysis under length,", t, "->", run(P(s), (99, 99))[:2])
    print("the same behind a call ->", run(P(dict(r=["length", "k"], k=["call", "f", ["a"]], a=["literal", "s8"]), f=dict(parameters=["q"], root="c", sites=dict(c=["case_of", "a", "option", [], "z"], a=["local", "f.q"], z=["literal", "e"]))), (99, 99))[2])
    print("\nwhat the marks do not show: n nested additions, each with both operands the same site (&)")
    for n in (1, 2, 4, 8, 12):
        s = {"x0": ["literal", "n1"]}
        for i in range(1, n + 1): s["x%d" % i] = ["prim", "add", ["x%d" % (i - 1)] * 2]
        g = P(s, root="x%d" % n); st, ev, pr = run(g, (10**9, 10**9)); t = N.emit_compact(g); u = N.emit_nested(g)
        print("  n=%d: marks ! in the text %d (NESTED %d), bytes %d, paid events %d, paid %s" % (n, t.count("!"), u.count("!"), len(t), sum(e["event_debit"] != [0, 0] for e in ev), ev[-1]["committed_pair"]))
    g = P({"r": ["prim", "sub", ["a", "a"]], "a": ["prim", "add", ["b", "b"]], "b": ["local", "d.p"]})
    print(N.emit_compact(g), N.emit_nested(g), O.inverse(g), sep="")
    print([(e["site"], e["visit"], e["event_debit"]) for e in run(g, (999, 99))[1]])
    print("\nsame text, other data: P1 of the packet with other inputs")
    p1 = P(dict(a=["local", "d.p"], b=["literal", "n1"], r=["prim", "add", ["a", "b"]]))
    for l in ("n0", "n2", "n8", "n12", "t9"): st, ev, pr = run(p1, (10**6, 10**6), l); print("  input", str(V[l])[:12], "sum pays", ev[-1]["event_debit"])
    print("\nhold: fragments of an add that is short of one construction, and of one that pays")
    st, ev, pr = run(p1, (999, 1), "n2"); print("  short:", [next(iter(set(f) & {"kind", "phase", "fragment"}), "") and (f.get("phase") or f.get("kind") or f.get("fragment")) or sorted(f) for f in ev[-1]["fragments"]], ev[-1]["event_debit"])
    st, ev, pr = run(p1, (999, 99), "n2"); print("  paid: ", [next(iter(set(f) & {"kind", "phase", "fragment"}), "") and (f.get("phase") or f.get("kind") or f.get("fragment")) or sorted(f) for f in ev[-1]["fragments"]], ev[-1]["event_debit"])
    print(" keys of an event:", sorted(ev[-1]))
