#!/usr/bin/env python3
"""A small evaluator of edition 3, written from the page SHEET.md alone. It recounts results and prices without the reference evaluator.
run(start) gives (ending, text, [work, construction], steps). Values: int, ("t", fields), ("c", choice, number, content)."""
import sys
sys.setrecursionlimit(100000)
PLANT = False                      # a wrong price on purpose
bits = lambda n: max(1, n.bit_length())
h = lambda v: bits(v) if isinstance(v, int) else 1
EMPTY = ("t", ()); NONE = ("c", "option", 0, EMPTY)
def show(v):
    if isinstance(v, int): return str(v)
    if v[0] == "t": return "⟨" + ",".join(map(show, v[1])) + "⟩"
    return f"{v[1]}.{v[2]}({show(v[3])})"
class End(Exception): pass
def value(pool, name):
    v = pool[name]
    if isinstance(v, int): return v
    if v[0] == "natural": assert len(v[2]) == v[1]; return int(v[2][::-1], 2)
    if v[0] == "tuple": return ("t", tuple(value(pool, x) for x in v[1]))
    return ("c", v[1], v[3], value(pool, v[4]))
def run(d):
    left = [d["grant"]["W"], d["grant"]["C"]]; paid = [0, 0]; steps = []; defs = d["program"]["definitions"]; pool = d["pool"]
    cut = d["context"]["schedule"] if isinstance(d["context"]["schedule"], dict) else None; visits = {}
    def pay(event, site, w, c):
        visits[site] = visits.get(site, 0) + 1
        if w > left[0] or c > left[1]:
            steps.append((event, site, [0, 0], list(left))); raise End("stop", "work" if w > left[0] else "construction", site)
        left[0] -= w; left[1] -= c; paid[0] += w; paid[1] += c; steps.append((event, site, [w, c], list(left)))
        if cut and cut["after"] == "commit" and ".".join(cut["selection"][:2]) == site and cut["selection"][2] == visits[site]: raise End("cut", cut["cause"], site)
    def ev(D, s, env):
        while True:
            e = defs[D]["sites"][s]; k = e[0]; at = f"{D}.{s}"
            if k == "local": pay(k, at, 1, 0); return env[e[1]]
            if k == "literal": pay(k, at, 1, 0); return value(pool, e[1])
            if k == "let": env = {**env, at: ev(D, e[1], env)}; s = e[2]; continue
            if k == "case_of":
                v = ev(D, e[1], env)
                if isinstance(v, int) or v[0] != "c" or v[1] != e[2]: return NONE
                for i, (j, b) in enumerate(e[3]):
                    if j == v[2]: env = {**env, f"{at}.b{i}": v[3]}; s = b; break
                else: s = e[4]
                continue
            if k == "call":
                a = [ev(D, x, env) for x in e[2]]; pay(k, at, 1, 0); D = e[1]; f = defs[D]
                if "root" in f: env = {f"{D}.{p}": x for p, x in zip(f["parameters"], a)}; s = f["root"]; continue
                for i, r in enumerate(f["rules"]):
                    got = {}
                    def fits(p, v):
                        if p[0] == "var": got[f"{D}.r{i}.{p[1]}"] = v; return True
                        if isinstance(v, int) or v[0] != "c" or (v[1], v[2]) != (p[1], p[2]): return False
                        return fits(p[3][0], v[3]) if p[3] else v[3] == EMPTY
                    if all([fits(p, v) for p, v in zip(r["patterns"], a)]): env = got; s = r["body"]; break
                else: raise End("failure", (D, [show(x) for x in a]), at)
                continue
            if k == "tuple":
                f = [ev(D, x, env) for x in e[1]]; pay(k, at, sum(map(h, f)) + len(f) + 1, len(f) + 1); return ("t", tuple(f))
            if k == "case": v = ev(D, e[3], env); pay(k, at, h(v) + 2, 2); return ("c", e[1], e[2], v)
            if k == "length":
                v = ev(D, e[1], env); ok = not isinstance(v, int) and v[0] == "t"
                if ok: n = len(v[1]); pay(k, at, 1 + bits(n), bits(n)); return n
                pay(k, at, h(v) + 1, 0); return NONE
            if k == "get":
                v, i = ev(D, e[1], env), ev(D, e[2], env)
                if not isinstance(v, int) and v[0] == "t" and isinstance(i, int) and i < len(v[1]): pay(k, at, 2 + bits(i), 0); return v[1][i]
                pay(k, at, h(v) + h(i) + 1, 0); return NONE
            x, y = (ev(D, z, env) for z in e[2]); op = e[1]
            if not (isinstance(x, int) and isinstance(y, int)): pay(op, at, h(x) + h(y) + 1, 0); return NONE
            a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
            if op == "add": pay(op, at, a + b + 3 * (m + 1) + 4 * p + PLANT, bits(x + y)); return x + y
            if op == "sub": z = max(x - y, 0); pay(op, at, 2 * a + b + 2 * (m + 1) + 4 * p, bits(z)); return z
            pay("compare", at, a + b + 4 + 4 * p + (2 * m if a == b else 0), 2); return ("c", "order", 0 if x < y else 1 if x == y else 2, EMPTY)
    E = d["program"]["entry"]; f = defs[E]
    try:
        pay("entry", f"{E}.entry", 1, 0); v = ev(E, f["root"], {f"{E}.{f['parameters'][0]}": value(pool, d["admissions"][d["offered"][0]])})
        return "result", show(v), paid, steps
    except End as x: return x.args[0], x.args[1:], paid, steps
