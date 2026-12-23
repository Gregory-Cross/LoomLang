"""Every single place of an input with zeros replaced by each of four wrong things: the empty tuple, none, a case holding the empty tuple, an unwrapped 0.
This aims at the one fault known from the helpers (0 times a wrong kind). 'plant' lets the kind guards answer 1 for everything."""
import sys, io, contextlib, collections
from common0373 import *; import certs as c
with contextlib.redirect_stdout(io.StringIO()): exec(open("edges.py").read().split('print("== whole')[0]); exec(open("malformed.py").read().split("F = lambda")[0].replace("int(sys.argv[1]), int(sys.argv[2])", "0, 0").replace("len(sys.argv) > 3", "len(sys.argv) > 1"))
Z = c.z(0); f0 = (Z, 1); h = c.fr(1, 2)
CASES = [("library", o, v) for o, v in (("mul", (Z, Z)), ("mul", (Z, c.z(-3))), ("div", (Z, c.z(-3))), ("div", (c.z(4), Z)), ("check", (Z, c.z(2), Z, Z)), ("frac_add", (f0, h)), ("frac_mul", (f0, h)), ("frac_div", (f0, h)), ("frac_cmp", (f0, h)), ("frac_inv", (h,)), ("frac_read", ((Z, 4),)),
  ("frac_gcdpublic", (0, 6)), ("frac_solve", (h, f0, f0, h, h, f0)), ("frac_checkadd", (f0, h, h, Z, c.z(1))), ("frac_checkmul", (f0, h, (Z, 2), Z, Z)))]
CASES += [("snf", None, diag([1, 0], 2, 2)), ("ob", None, (2, 1, ((c.z(2),), (Z,)), (c.z(1), Z), (c.z(1), Z), c.z(2), (c.z(1),), Z, c.z(1))), ("poly", None, c.factor([0, 1], [1, 1])), ("poly", None, c.eisen([2, 0, 1], 2, 0)),
  ("poly", None, c.modrows([1, 1, 1], [(2, [[1, 1, 1]])])), ("pell", None, c.pell(2, 0)), ("pell", None, c.pell(3, 2)), ("prime", None, c.prime(5)), ("prime", None, c.composite(9, 3, 3))]
tot = collections.Counter(); kinds = collections.Counter()
for f, op, v in CASES:
    a, b = old(f), new(f)
    if plant:
        for d in (a, b):
            for g in ("z_isint", "z_isnat", "frac_isint", "frac_isnat", "isnat", "q_isint", "q_isnat"):
                q = d["program"]["definitions"].get(g)
                if q: d["program"]["definitions"][g] = dict(parameters=["a"], root="r", sites=dict(r=["literal", "one"]))
    if op: a, b = at(a, op), at(b, op)
    ok = {q[0] for q in a["declarations"]} | {"option"}; n = dif = 0
    bads = [E, Case("option", 0, E), Case("zrow", 0, E) if "zrow" in ok else Case("truth", 0, E), 0]
    for p in list(paths(v))[1:]:
        for w in bads:
            u = edit(v, p, lambda x: w)
            x, y = run(BASE, start(a, u, "a3b-pair", 300000, 50000)), run(DRAFT, start(b, u, "a4-pair", 300000, 50000)); n += 1
            same = (x["kind"], x["value"]) == (y["kind"], y["value"]); dif += not same; tot[same] += 1; kinds[f, x["kind"], str(x["value"])[:14], str(y["value"])[:14]] += 1
            if not same and dif < 2: print("  DIFFERENT", f, op or "", u if op else p, w, "| old", x["kind"], str(x["value"])[:60], "| new", y["kind"], str(y["value"])[:60], flush=True)
    print(f, op or "", "inputs", n, "different", dif, flush=True)
print("TOTAL same", tot[True], "different", tot[False])
for k, m in sorted(kinds.items()) if not plant else (): print("  ", *k, m) if k[0] != "library" else None
