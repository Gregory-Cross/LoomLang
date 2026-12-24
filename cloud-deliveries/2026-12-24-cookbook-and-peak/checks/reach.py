#!/usr/bin/env python3
"""A count of my own of what a run holds, for runs that end with a result: python3 -B reach.py START.json {stays|goes}

Written from the words on the page (and the sheet's prices of construction), not from alive.js or alive.py. It runs the program itself and
owns no counters: at every step it walks from the names and waiting parts of all open calls to every value that can still be reached,
and adds up those that the run made. Prints one row [values, calls, names, asked] for each step."""
import json, sys, threading
class V:
    __slots__ = ("k", "a", "b", "made")
    def __init__(s, k, a, b=None, made=False): s.k, s.a, s.b, s.made = k, a, b, made
bits = lambda n: max(1, n.bit_length())
cells = lambda v: bits(v.a) if v.k == "n" else 1 + len(v.a) if v.k == "t" else 2
UNIT = V("t", []); NONE = V("c", ("option", 0), UNIT)
class Frame:
    def __init__(s, env): s.env, s.temps, s.keeps = env, [], 0
class Run:
    def __init__(s, start, goes):
        s.goes, s.defs, s.frames, s.rows, s.pool = goes, start["program"]["definitions"], [], [], {}
        s.raw = start["pool"]
    def const(s, name):
        if name not in s.pool:
            r = s.raw[name]
            s.pool[name] = V("n", r) if isinstance(r, int) else V("t", [s.const(x) for x in r[1]]) if r[0] == "tuple" else V("n", int(r[2][::-1], 2)) if r[0] == "natural" else V("c", (r[1], r[3]), s.const(r[4]))
        return s.pool[name]
    def step(s, asked):
        seen, todo = {}, [v for f in s.frames for v in (*f.env.values(), *f.temps)]
        while todo:
            v = todo.pop()
            if id(v) in seen: continue
            seen[id(v)] = v; todo += v.a if v.k == "t" else [v.b] if v.k == "c" else []
        s.rows.append([sum(cells(v) for v in seen.values() if v.made), len(s.frames), sum(f.keeps for f in s.frames), asked])
    def main(s, entry, x):
        s.step(1); s.frames.append(Frame({f"{entry}.{s.defs[entry]['parameters'][0]}": x})); v = s.body(entry); s.frames.pop(); return v
    def body(s, d):
        """Run the definition d whose frame is on top; a call that takes the frame over goes round here."""
        while True:
            f, D = s.frames[-1], s.defs[d]
            if "root" in D: root = D["root"]
            else:
                args = list(f.env.values())
                for i, r in enumerate(D["rules"]):
                    m = {}
                    if all(match(p, v, m) for p, v in zip(r["patterns"], args)): break
                else: raise SystemExit("no rule fits: not for this count")
                f.env.update({f"{d}.r{i}.{k}": v for k, v in m.items()}); root = r["body"]
            got = s.ev(d, root, True)
            if not isinstance(got, tuple): return got
            d, env = got; s.frames[-1] = Frame(env)
    def ev(s, d, name, last):
        f, mine = s.frames[-1], []
        while True:
            e = s.defs[d]["sites"][name]; op = e[0]
            if op == "let": f.env[f"{d}.{name}"] = s.ev(d, e[1], False); mine.append(f"{d}.{name}"); name = e[2]; continue
            if op == "case_of":
                v = s.ev(d, e[1], False)
                if v.k != "c" or v.a[0] != e[2]: out = NONE; break
                hit = [i for i, (n, _) in enumerate(e[3]) if n == v.a[1]]
                if hit: f.env[f"{d}.{name}.b{hit[0]}"] = v.b; mine.append(f"{d}.{name}.b{hit[0]}"); name = e[3][hit[0]][1]
                else: name = e[4]
                del v; continue
            if op == "call":
                for a in e[2]: f.temps.append(s.ev(d, a, False))
                n = len(e[2]); params = s.defs[e[1]]["parameters"]
                if last and (s.goes or e[1] == d): s.step(0); return e[1], dict(zip([f"{e[1]}.{p}" for p in params], f.temps[-n:]))
                keep = len(f.env) + len(f.temps) - n; s.step(1 + keep)
                args = f.temps[-n:]; del f.temps[-n:]; f.keeps = keep
                s.frames.append(Frame(dict(zip([f"{e[1]}.{p}" for p in params], args)))); del args
                out = s.body(e[1]); s.frames.pop(); f.keeps = 0; break
            if op == "local": s.step(0); out = f.env[e[1]]; break
            if op == "literal": s.step(0); out = s.const(e[1]); break
            subs = e[1] if op == "tuple" else e[2] if op == "prim" else [e[3]] if op == "case" else e[1:]
            for a in subs: f.temps.append(s.ev(d, a, False))
            n = len(subs); args = f.temps[len(f.temps) - n:]
            out, asked = apply(e, args); s.step(asked); del f.temps[len(f.temps) - n:], args; break
        for m in mine: del f.env[m]
        return out
def match(p, v, m):
    if p[0] == "var": m[p[1]] = v; return True
    return v.k == "c" and v.a == (p[1], p[2]) and (match(p[3][0], v.b, m) if p[3] else v.b.k == "t" and not v.b.a)
def apply(e, a):
    new = lambda *x: V(*x, made=True)
    if e[0] == "tuple": v = new("t", a); return v, cells(v)
    if e[0] == "case": return new("c", (e[1], e[2]), a[0]), 2
    if e[0] == "length": return (new("n", len(a[0].a)), bits(len(a[0].a))) if a[0].k == "t" else (NONE, 0)
    if e[0] == "get": return (a[0].a[a[1].a] if a[0].k == "t" and a[1].k == "n" and a[1].a < len(a[0].a) else NONE), 0
    if a[0].k != "n" or a[1].k != "n": return NONE, 0
    x, y = a[0].a, a[1].a; op = e[1]
    if op == "compare": return new("c", ("order", (x > y) - (x < y) + 1), UNIT), 2
    if op == "divmod":
        return divide(x, y)
    n = {"add": x + y, "sub": max(0, x - y), "mul": x * y, "shl": x << y, "shr": x >> y, "and": x & y, "or": x | y, "xor": x ^ y}[op]
    v = new("n", n); return v, bits(n)
def divide(x, y):
    if y == 0: raise SystemExit("division by 0: not for this count")
    q, r = V("n", x // y, None, True), V("n", x % y, None, True); return V("t", [q, r], None, True), 3 + bits(q.a) + bits(r.a)
def rows(start, goes):
    r = Run(start, goes); p = start["program"]["entry"]; value = r.main(p, r.const(start["admissions"][start["offered"][0]])); return r.rows
if __name__ == "__main__":
    sys.setrecursionlimit(10 ** 6); threading.stack_size(512 * 2 ** 20)
    t = threading.Thread(target=lambda: print(json.dumps(rows(json.load(open(sys.argv[1])), sys.argv[2] == "goes")))); t.start(); t.join()
