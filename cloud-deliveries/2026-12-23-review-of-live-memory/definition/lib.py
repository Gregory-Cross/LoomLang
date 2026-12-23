"""Reviewer's own tools: a small notation for programs, the translation to a start document,
and a second counter ("model") in which each of the three choices can be changed.
Notation: "x" reads a name; an int is a literal; ("let",x,i,b); ("call",f,[..]); ("tup",[..]);
("case",name,j,p); ("of",s,name,[(j,x,b)..],else|None); ("add"|"sub"|"cmp",a,b); ("len",t); ("get",t,i)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks"))
from runner import run, envelope
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build-new", "evaluator")
sys.setrecursionlimit(20000)
PRIM = {"add": "add", "sub": "sub", "cmp": "compare"}
BIG = 10**7

def document(defs, entry, value, W=BIG, C=BIG, L=BIG):
    pool, out = {}, {}
    def lab(content, pre="v"):
        for k, v in pool.items():
            if v == content: return k
        k = "%s%d" % (pre, len(pool)); pool[k] = content; return k
    def val(v):
        if isinstance(v, int): return lab(v)
        if v[0] == "tup": return lab(["tuple", [val(u) for u in v[1]]])
        return lab(["case", v[1], {"option": 2, "order": 3, "truth": 2}[v[1]], v[2], val(v[3])])
    for d, (params, body) in defs.items():
        sites = {}
        def go(e, env):
            s = "s%02d" % len(sites); sites[s] = None; k = lambda x: go(x, env)
            if isinstance(e, str): f = ["local", env[e]]
            elif isinstance(e, int): f = ["literal", lab(e)]
            elif e[0] == "let": f = ["let", k(e[2]), go(e[3], {**env, e[1]: "%s.%s" % (d, s)})]
            elif e[0] == "call": f = ["call", e[1], [k(x) for x in e[2]]]
            elif e[0] == "tup": f = ["tuple", [k(x) for x in e[1]]]
            elif e[0] == "case": f = ["case", e[1], e[2], k(e[3])]
            elif e[0] in PRIM: f = ["prim", PRIM[e[0]], [k(e[1]), k(e[2])]]
            elif e[0] == "len": f = ["length", k(e[1])]
            elif e[0] == "get": f = ["get", k(e[1]), k(e[2])]
            elif e[0] == "of":
                sub = k(e[1])
                br = [[j, go(b, {**env, x: "%s.%s.b%d" % (d, s, n)})] for n, (j, x, b) in enumerate(e[3])]
                f = ["case_of", sub, e[2], br, None if e[4] is None else k(e[4])]
            sites[s] = f; return s
        r = go(body, {p: "%s.%s" % (d, p) for p in params})
        out[d] = {"parameters": list(params), "sites": sites, "root": r}
    return {"admissions": {"input": val(value)}, "pool": pool, "offered": ["input"],
            "grant": {"W": W, "C": C, "L": L}, "program": {"entry": entry, "definitions": out}}

def official(defs, entry, value, **g):
    code, lines, err, raw = run(IMG, envelope(document(defs, entry, value, **g)))
    assert code == 0 and lines, err
    last = lines[-1]
    checks = []
    for l in lines:
        for f in l.get("fragments", []) or []:
            if f.get("phase") == "LiveCheck": checks.append((l.get("site"), f["values"], f["rooms"], f["growth"], f["deficit"]))
    return {"largest": last.get("largest_alive"), "out": last.get("projection"), "checks": checks, "lines": lines}

# ---- the second counter -------------------------------------------------
class Val:
    def __init__(s, kind, data, kids, cost): s.kind, s.data, s.kids, s.cost = kind, data, kids, cost
def width(n): return max(1, n.bit_length())
def doc(v):
    if isinstance(v, int): return Val("n", v, (), 0)
    if v[0] == "tup": return Val("t", None, tuple(map(doc, v[1])), 0)
    return Val("c", (v[1], v[2]), (doc(v[3]),), 0)
UNIT = Val("t", None, (), 0); NONE = Val("c", ("option", 0), (UNIT,), 0)
def free(e):
    if isinstance(e, str): return {e}
    if isinstance(e, int): return set()
    if e[0] == "let": return free(e[2]) | (free(e[3]) - {e[1]})
    if e[0] == "call": return set().union(*map(free, e[2])) if e[2] else set()
    if e[0] == "tup": return set().union(*map(free, e[1])) if e[1] else set()
    if e[0] == "case": return free(e[3])
    if e[0] == "of":
        r = free(e[1]) | (free(e[4]) if e[4] is not None else set())
        for j, x, b in e[3]: r |= free(b) - {x}
        return r
    if e[0] == "len": return free(e[1])
    return free(e[1]) | free(e[2])
def kidsof(e): return e[2] if e[0] == "call" else e[1] if e[0] == "tup" else [e[3]] if e[0] == "case" else [e[1]] if e[0] == "len" else [e[1], e[2]]
def r(e):
    if isinstance(e, (str, int)): return 1
    if e[0] == "let": return max(r(e[2]), 1 + r(e[3]))
    if e[0] == "of": return max([r(e[1])] + [1 + r(b) for _, _, b in e[3]] + ([r(e[4])] if e[4] is not None else []))
    return max([1] + [i + r(k) for i, k in enumerate(kidsof(e))])
def room(d): return 1 + len(d[0]) + r(d[1])

def model(defs, entry, value, hold="scope", rooms="room", check="with", tail="self"):
    """hold: scope | read (last read by the text) | wait (scope, but at an ordinary call the names that are
    not read later are let go).  rooms: room | none | one | site.  check: with | without (operands that die).
    tail: self | names (a last-place call to another definition lets go of names, room stays) | all (it jumps)."""
    frames, vals = [], []         # frame: dict(names=[[name,val]], ops=[val], room, w)
    peak = [0, 0]
    def V(extra=()):
        seen, st = {}, list(extra)
        for f in frames: st += [v for _, v in f["names"]] + f["ops"]
        while st:
            v = st.pop()
            if id(v) in seen: continue
            seen[id(v)] = v.cost; st += v.kids
        return sum(seen.values())
    def R():
        if rooms == "none": return 0
        if rooms == "one": return len(frames)
        if rooms == "room": return sum(f["room"] for f in frames)
        best = low = 0
        for f in frames: best = max(best, low + f["room"]); low += f["w"] or 0
        return best
    def note(extra=()): peak[0] = max(peak[0], V(extra) + R())
    def drop(f, keep): f["names"] = [b for b in f["names"] if b[0] in keep]
    def enter(d, args, new):
        ps, body = defs[d]
        f = dict(names=[[p, a] for p, a in zip(ps, args)], ops=[], room=room(defs[d]), w=None)
        if new: frames.append(f)
        else: frames[-1] = f
        note()
        while True:
            f = frames[-1]
            if hold == "read": drop(f, free(body))
            res = ev(body, set(), True)
            if res.__class__ is tuple:
                _, d2, a2 = res; ps, body = defs[d2]
                frames[-1] = dict(names=[[p, a] for p, a in zip(ps, a2)], ops=[], room=room(defs[d2]), w=None)
                if d2 != d: note()
                d = d2; continue
            frames.pop(); return res
    def ev(e, after, last):
        f = frames[-1]
        if isinstance(e, str):
            v = next(b[1] for b in reversed(f["names"]) if b[0] == e)
            if hold == "read" and e not in after: f["names"] = [b for b in f["names"] if b[0] != e]
            return v
        if isinstance(e, int): return doc(e)
        if e[0] == "let":
            v = ev(e[2], after | (free(e[3]) - {e[1]}), False); f["names"].append([e[1], v])
            if hold == "read" and e[1] not in free(e[3]): f["names"].pop()
            res = ev(e[3], after, last)
            if res.__class__ is Val: f["names"] = [b for b in f["names"] if b[0] != e[1]]
            return res
        if e[0] == "of":
            fs = [free(b) - {x} for _, x, b in e[3]] + ([free(e[4])] if e[4] is not None else [])
            s = ev(e[1], after | set().union(*fs), False)
            if s.kind != "c" or s.data[0] != e[2]: return NONE
            for j, x, b in e[3]:
                if j == s.data[1]:
                    f["names"].append([x, s.kids[0]])
                    if hold == "read": drop(f, after | free(b))
                    res = ev(b, after, last)
                    if res.__class__ is Val: f["names"] = [q for q in f["names"] if q[0] != x]
                    return res
            if hold == "read": drop(f, after | free(e[4]))
            return ev(e[4], after, last)
        ks = kidsof(e); base = len(f["ops"])
        for i, k in enumerate(ks):
            f["ops"].append(ev(k, after | set().union(set(), *map(free, ks[i + 1:])), False))
        a = f["ops"][base:]
        if e[0] == "call":
            if last and (tail == "all" or e[1] == cur[-1]):
                cur[-1] = e[1]; return ("jump", e[1], a)
            del f["ops"][base:]
            if hold == "wait" or hold == "read": drop(f, after)
            if last and tail == "names": f["names"] = []
            f["w"] = 1 + len(f["names"]) + len(f["ops"])
            cur.append(e[1]); res = enter(e[1], a, True); cur.pop(); f["w"] = None
            return res
        n = lambda v: v.kind == "n"
        o = e[0]
        if o == "tup": v = Val("t", None, tuple(a), 1 + len(a))
        elif o == "case": v = Val("c", (e[1], e[2]), (a[0],), 2)
        elif o == "len": v = Val("n", len(a[0].kids), (), width(len(a[0].kids))) if a[0].kind == "t" else NONE
        elif o == "get": v = (a[0].kids[a[1].data] if a[1].data < len(a[0].kids) else NONE) if a[0].kind == "t" and n(a[1]) else NONE
        elif not (n(a[0]) and n(a[1])): v = NONE
        elif o == "cmp": v = Val("c", ("order", 0 if a[0].data < a[1].data else 1 if a[0].data == a[1].data else 2), (UNIT,), 2)
        else:
            m = a[0].data + a[1].data if o == "add" else max(0, a[0].data - a[1].data); v = Val("n", m, (), width(m))
        if v.cost and o != "get":
            if check == "without":
                del f["ops"][base:]; note([v])
            else: note([v])
        del f["ops"][base:]
        return v
    cur = [entry]
    enter(entry, [doc(value)], True)
    return peak[0]
