#!/usr/bin/env python3
"""Own price sums for the page's programs, written from the rows of EDITION.md (E3-b) only.
Usage: python3 prices.py PROGRAM.json...   prints W,C, paid events, result and the price of each paid site."""
import json, sys

class Stop(Exception): pass
bits = lambda n: max(1, n.bit_length())
h = lambda v: bits(v) if isinstance(v, int) else 1      # a tuple or a case counts one

def run(doc):
    pool = doc["pool"]
    def val(l):
        v = pool[l]
        if isinstance(v, int): return v
        if v[0] == "tuple": return ("t", [val(x) for x in v[1]])
        return ("c", v[1], v[3], val(v[4]))
    left = [doc["grant"]["W"], doc["grant"]["C"]]; bill = []
    def pay(site, w, c, x):
        if w > left[0]: raise Stop("work", site, w - left[0])
        if c > left[1]: raise Stop("construction", site, c - left[1])
        left[0] -= w; left[1] -= c; bill.append((site, w, c)); return x
    defs = doc["program"]["definitions"]
    def match(p, v, env):
        if p[0] == "var": env[p[1]] = v; return True
        _, name, j, kids = p
        if not (isinstance(v, tuple) and v[0] == "c" and v[1:3] == (name, j)): return False
        return match(kids[0], v[3], env) if kids else v[3] == ("t", [])
    def body(d, args):
        D = defs[d]
        if "rules" in D:
            for i, r in enumerate(D["rules"]):
                e = {}
                if all(match(p, a, e) for p, a in zip(r["patterns"], args)):
                    return ev(d, r["body"], {f"{d}.r{i}.{k}": v for k, v in e.items()})
            raise Stop("unmatched", d, 0)
        return ev(d, D["root"], {f"{d}.{p}": a for p, a in zip(D["parameters"], args)})
    def ev(d, s, env):
        n = defs[d]["sites"][s]; at = f"{d}.{s}"; k = n[0]
        if k == "local": return pay(at, 1, 0, env[n[1]])
        if k == "literal": return pay(at, 1, 0, val(n[1]))
        if k == "call":
            a = [ev(d, x, env) for x in n[2]]; pay(at, 1, 0, None); return body(n[1], a)
        if k == "tuple":
            a = [ev(d, x, env) for x in n[1]]
            return pay(at, sum(map(h, a)) + len(a) + 1, len(a) + 1, ("t", a))
        if k == "get":
            t, i = ev(d, n[1], env), ev(d, n[2], env)
            return pay(at, 2 + bits(i), 0, t[1][i])
        if k == "case_of":
            v = ev(d, n[1], env); arm = dict(map(tuple, n[3])).get(v[2], n[4])
            return ev(d, arm, env)
        if k == "prim":
            x, y = (ev(d, z, env) for z in n[2]); a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2))
            if n[1] == "add": return pay(at, a+b+(m+1)+4*p+2*(m+1), bits(x+y), x+y)
            if n[1] == "compare":
                o = (x > y) - (x < y) + 1
                return pay(at, a+b+3+4*p+1+(2*m if a == b else 0), 2, ("c", "order", o, ("t", [])))
        raise SystemExit(f"no row for {n}")
    show = lambda v: str(v) if isinstance(v, int) else "⟨" + ",".join(map(show, v[1])) + "⟩" if v[0] == "t" else f"{v[1]}.{v[2]}({show(v[3])})"
    try:
        e = doc["program"]["entry"]; pay("entry", 1, 0, None)
        out = "returns " + show(body(e, [val(doc["admissions"][doc["offered"][0]])]))
    except Stop as s: out = "stops %s at %s, short by %s" % s.args
    return sum(b[1] for b in bill), sum(b[2] for b in bill), len(bill), out, bill

if __name__ == "__main__":
    for f in sys.argv[1:]:
        w, c, n, out, bill = run(json.load(open(f)))
        print(f"{f.rsplit('/',1)[-1]}: ({w}, {c}) in {n} paid events; {out}")
        if n < 20: print("   " + ", ".join(f"{s} {a}/{b}" for s, a, b in bill))
