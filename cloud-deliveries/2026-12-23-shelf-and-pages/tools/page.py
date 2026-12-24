"""An evaluator of edition 3 for public answers only, written from EDITION.md (E3-b, E3-c, E3-e). No rules, no admission.
usage: python3 page.py DOCUMENT... prints one line per document and observer"""
import json, pathlib, sys, threading
sys.setrecursionlimit(1 << 20); threading.stack_size(1 << 29)
NONE = ("case", "option", 0, ("tuple", ()))
def bits(n):                                   # length of the binary writing, bits(0) = 1; counted, not taken from a library
    k = 1
    while n > 1: n >>= 1; k += 1
    return k
def h(v): return bits(v) if isinstance(v, int) else 1
class End(Exception): pass
def text(v):
    if isinstance(v, int): return str(v)
    if v[0] == "tuple": return "⟨" + ",".join(map(text, v[1])) + "⟩"
    return f"{v[1]}.{v[2]}({text(v[3])})"
def run(doc, linked):
    pool, defs = doc["pool"], doc["program"]["definitions"]; W, C = doc["grant"]["W"], doc["grant"]["C"]
    paid = [0, 0]; visits = {}; sample = [None]; memo = {}
    sel, plan = tuple(doc["selection"]), doc["context"]["schedule"]
    plan = None if isinstance(plan, str) else (tuple(plan["selection"]), plan["after"], plan["cause"])
    def value(k):
        if k not in memo:
            e = pool[k]
            memo[k] = (e if isinstance(e, int) else int(e[2][::-1], 2) if e[0] == "natural" else ("tuple", tuple(map(value, e[1])))
                       if e[0] == "tuple" else ("case", e[1], e[3], value(e[4])))
        return memo[k]
    def pay(d, s, w, c, act):
        n = visits[d, s] = visits.get((d, s), 0) + 1
        here = plan and plan[0] == (d, s, n)
        if here and plan[1] == "before-quote": raise End("interrupted", {"stop": {"cause": plan[2]}})
        if w > W - paid[0]: raise End("cut", {"stop": {"axis": "work"}})
        r = act()                                                 # the value also gives the construction of add, sub
        c = c if c is not None else bits(r)
        if c > C - paid[1]: raise End("cut", {"stop": {"axis": "construction"}})
        if here and plan[1] == "hold": raise End("interrupted", {"stop": {"cause": plan[2]}})
        paid[0] += w; paid[1] += c
        if sel == (d, s, n): sample[0] = [[w, c], [W - paid[0], C - paid[1]]]
        if here: raise End("interrupted", {"stop": {"cause": plan[2]}})
        return r
    def ev(d, s, env):
        while True:                                               # a call in last place replaces the activation
            e = defs[d]["sites"][s]; k = e[0]
            if k == "literal": return pay(d, s, 1, 0, lambda: value(e[1]))
            if k == "local": return pay(d, s, 1, 0, lambda: env[e[1]])
            if k == "let": env = {**env, d + "." + s: ev(d, e[1], env)}; s = e[2]; continue
            if k == "call":
                a = [ev(d, x, env) for x in e[2]]; pay(d, s, 1, 0, lambda: 0)
                d = e[1]; env = {d + "." + p: v for p, v in zip(defs[d]["parameters"], a)}; s = defs[d]["root"]; continue
            if k == "tuple":
                a = [ev(d, x, env) for x in e[1]]; return pay(d, s, sum(map(h, a)) + len(a) + 1, len(a) + 1, lambda: ("tuple", tuple(a)))
            if k == "case":
                v = ev(d, e[3], env); return pay(d, s, h(v) + 2, 2, lambda: ("case", e[1], e[2], v))
            if k == "case_of":
                v = ev(d, e[1], env)
                if isinstance(v, int) or v[0] != "case" or v[1] != e[2]: return NONE
                for i, (j, body) in enumerate(e[3]):
                    if j == v[2]: env = {**env, f"{d}.{s}.b{i}": v[3]}; s = body; break
                else: s = e[4]
                continue
            if k == "length":
                t = ev(d, e[1], env)
                if isinstance(t, int) or t[0] != "tuple": return pay(d, s, h(t) + 1, 0, lambda: NONE)
                j = len(t[1]); return pay(d, s, 1 + bits(j), bits(j), lambda: j)
            if k == "get":
                t = ev(d, e[1], env); i = ev(d, e[2], env)
                if isinstance(t, int) or t[0] != "tuple" or not isinstance(i, int) or i >= len(t[1]): return pay(d, s, h(t) + h(i) + 1, 0, lambda: NONE)
                return pay(d, s, 2 + bits(i), 0, lambda: t[1][i])
            assert k == "prim", k
            x = ev(d, e[2][0], env); y = ev(d, e[2][1], env)
            if not (isinstance(x, int) and isinstance(y, int)): return pay(d, s, h(x) + h(y) + 1, 0, lambda: NONE)
            a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
            if e[1] == "add": return pay(d, s, a + b + (m + 1) + 4 * p + 2 * (m + 1), None, lambda: x + y)
            if e[1] == "sub": return pay(d, s, a + b + a + 4 * p + 2 * (m + 1), None, lambda: x - y if x > y else 0)
            return pay(d, s, a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2, lambda: ("case", "order", 0 if x < y else 1 if x == y else 2, ("tuple", ())))
    m = doc["program"]["entry"]
    try:
        x = value(doc["admissions"][doc["offered"][0]]); pay(m, "entry", 1, 0, lambda: 0)
        r = ev(m, defs[m]["root"], {m + "." + defs[m]["parameters"][0]: x}); out = {"end": "returned", "result": r if isinstance(r, int) else text(r)}
    except End as e: out = {"end": e.args[0], **e.args[1]}
    out["paid"] = {"work": paid[0], "construction": paid[1]}
    if linked: out["selected_debit"], out["available"] = sample[0] or [[0, 0], [W - paid[0], C - paid[1]]]
    return out
def main():
    if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
    for f in sys.argv[1:]:
        doc = json.loads(pathlib.Path(f).read_bytes())
        for o in ("ordinary", "linked-exact"): print(json.dumps({"name": pathlib.Path(f).stem, "observer": o, **run(doc, o != "ordinary")}, ensure_ascii=False, sort_keys=True))
t = threading.Thread(target=main); t.start(); t.join()
