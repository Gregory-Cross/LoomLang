"""An evaluator of a4-live, written from text/EDITION.md (and text-last-read.patch) alone, before any patch was opened.
run(document, rule) with rule "scope" or "last". It keeps the set of holders literally (a list of cells, one for each
holder of table L-b) and finds V at every check by walking from all of them; nothing is counted up or down.
Returns {"events": [...], "end": ..., "largest": n}. The table OPS says what a priced operation asks and forms."""
import sys
sys.setrecursionlimit(1_000_000)

class Val:
    __slots__ = ("kind", "x", "slots", "formed", "cost")          # kind n: x number. t: slots. c: x = (choice, count, j), slots = (payload,)
    def __init__(s, kind, x, slots=(), formed=None, cost=0):
        s.kind, s.x, s.slots, s.formed, s.cost = kind, x, slots, formed, cost
def width(n): return max(1, n.bit_length())
def h(v): return width(v.x) if v.kind == "n" else 1
EMPTY = Val("t", None)
NONE = Val("c", ("option", 2, 0), (EMPTY,))
def show(v):
    return v.x if v.kind == "n" else [show(s) for s in v.slots] if v.kind == "t" else {"%s.%d" % (v.x[0], v.x[2]): show(v.slots[0])}

class End(Exception): pass

# ---- what an operation asks: (W, C, result, parts), result is a function of the maker, C the sum of what is formed
def two(f):                                                        # two naturals, else none for 1 + widths
    def g(a, b, new):
        if a.kind != "n" or b.kind != "n": return 1 + h(a) + h(b), 0, lambda: NONE
        return f(a.x, b.x, new)
    return g
def _p(a, b): return width(2 * (a + b + 2))
def _add(x, y, new):
    a, b = width(x), width(y); m = max(a, b); c = width(x + y)
    return a + b + (m + 1) + 4 * _p(a, b) + 2 * (m + 1), c, lambda: new("n", x + y, (), c)
def _sub(x, y, new):
    a, b = width(x), width(y); m = max(a, b); r = max(0, x - y); c = width(r)
    return a + b + a + 4 * _p(a, b) + 2 * (m + 1), c, lambda: new("n", r, (), c)
def _cmp(x, y, new):
    a, b = width(x), width(y); m = max(a, b); j = 0 if x < y else 1 if x == y else 2
    return a + b + 3 + 4 * _p(a, b) + 1 + (2 * m if a == b else 0), 2, lambda: new("c", ("order", 3, j), (EMPTY,), 2)
OPS = {"add": two(_add), "sub": two(_sub), "compare": two(_cmp)}
SIZED = {"add", "sub"}                                             # WorkCheck, WorkHold, SizePass, LiveCheck

def values(doc):
    pool, made = doc["pool"], {}
    def v(l):
        if l not in made:
            p = pool[l]
            if isinstance(p, int): made[l] = Val("n", p)
            elif p[0] == "natural": made[l] = Val("n", int(p[2][::-1], 2))
            elif p[0] == "tuple": made[l] = Val("t", None, tuple(v(q) for q in p[1]))
            else: made[l] = Val("c", (p[1], p[2], p[3]), (v(p[4]),))
        return made[l]
    return v

class Text:
    """What the text of one definition alone says: children, binders, reads, rooms, jumps."""
    def __init__(s, name, d):
        s.name, s.d, s.sites = name, d, d["sites"]
        s._reads, s._inner = {}, {}
        s.k = len(d["parameters"])
        s.jumps = set()
        for r in ([d["root"]] if "root" in d else [r["body"] for r in d["rules"]]): s.tail(r)
        if "root" in d: s.room = 1 + s.k + s.r(d["root"])
        else: s.room = 1 + s.k + max([len(s.vars(r)) + s.r(r["body"]) for r in d["rules"]], default=0)
    def vars(s, rule):
        out = []
        def go(p):
            if p[0] == "var": out.append(p[1])
            else: [go(q) for q in p[3]]
        [go(p) for p in rule["patterns"]]
        return out
    def kids(s, e):
        f = s.sites[e]; t = f[0]
        if t in ("local", "literal"): return []
        if t == "let": return [f[1], f[2]]
        if t in ("call", "prim"): return list(f[2])
        if t == "tuple": return list(f[1])
        if t == "case": return [f[3]]
        if t == "case_of": return [f[1]] + [b for _, b in f[3]] + ([f[4]] if f[4] is not None else [])
        if t in ("length",): return [f[1]]
        if t == "get": return [f[1], f[2]]
        raise ValueError(t)
    def reads(s, e):
        if e not in s._reads:
            f = s.sites[e]
            s._reads[e] = frozenset([f[1]]) if f[0] == "local" else frozenset().union(*(s.reads(c) for c in s.kids(e)))
        return s._reads[e]
    def inner(s, e):                                               # binders made at e or below
        if e not in s._inner:
            f = s.sites[e]; own = set()
            if f[0] == "let": own = {s.name + "." + e}
            if f[0] == "case_of": own = {"%s.%s.b%d" % (s.name, e, i) for i in range(len(f[3]))}
            s._inner[e] = frozenset(own).union(*(s.inner(c) for c in s.kids(e)))
        return s._inner[e]
    def tail(s, e):
        f = s.sites[e]
        if f[0] == "let": s.tail(f[2])
        elif f[0] == "case_of": [s.tail(b) for b in s.kids(e)[1:]]
        elif f[0] == "call" and f[1] == s.name: s.jumps.add(e)
    def r(s, e):
        f = s.sites[e]
        if f[0] in ("local", "literal"): return 1
        if f[0] == "let": return max(s.r(f[1]), 1 + s.r(f[2]))
        if f[0] == "case_of": return max([s.r(f[1])] + [1 + s.r(b) for _, b in f[3]] + ([s.r(f[4])] if f[4] is not None else []))
        return max([1] + [i + s.r(c) for i, c in enumerate(s.kids(e))])

class Machine:
    def __init__(m, doc, rule):
        m.doc, m.last = doc, rule == "last"
        m.v = values(doc)
        m.defs = {n: Text(n, d) for n, d in doc["program"]["definitions"].items()}
        m.W, m.C, m.L = (doc["grant"][a] for a in "WCL")
        m.cells, m.R, m.count, m.largest = {}, 0, 0, 0             # cells: every holder there is at this moment
        m.key, m.visits, m.events = 0, {}, []
        s = doc.get("context", {}).get("schedule", "no-external-interruption")
        m.stop = None if isinstance(s, str) else (tuple(s["selection"]), s["after"])
        m.stats = {}
    def tick(m, k): m.stats[k] = m.stats.get(k, 0) + 1
    def hold(m, v): m.key += 1; m.cells[m.key] = v; return m.key
    def drop(m, k): del m.cells[k]
    def V(m):
        seen, todo, total = set(), list(m.cells.values()), 0
        while todo:
            v = todo.pop()
            if id(v) in seen: continue
            seen.add(id(v)); todo.extend(v.slots)
            if v.formed is not None: total += v.cost
        return total
    def new(m, kind, x, slots, cost): m.count += 1; return Val(kind, x, tuple(slots), m.count, cost)
    def visit(m, d, e):
        n = m.visits[d, e] = m.visits.get((d, e), 0) + 1
        return n
    def event(m, d, e, kind, w, c, g, make, sized=None):
        """One event. Its operands are in cells and stay there. Returns the result, not yet held."""
        n = m.visit(d, e)
        at = m.stop[1] if m.stop and m.stop[0] == (d, e, n) else None
        ev = {"site": [d, e], "visit": n, "kind": kind, "price": [w, c], "formed": [], "live": None, "sized": sized}
        def out(end): ev["end"] = end; m.events.append(ev); raise End(end)
        if at == "before-quote": out(["stop", at])
        if w > m.W: out(["refused", "work", w - m.W])
        if c > m.C: out(["refused", "construction", c - m.C])
        if g:
            V = m.V(); a = V + m.R + g
            ev["live"] = [V, m.R, g, m.L, max(0, a - m.L), a <= m.L]
            if a > m.L: out(["refused", "live", a - m.L])
        if at == "hold": out(["stop", at])
        m.W -= w; m.C -= c
        if g: m.largest = max(m.largest, a)
        before = m.count
        v = make()
        ev["formed"] = list(range(before + 1, m.count + 1))
        ev["left"] = [m.W, m.C]
        if v is not None: ev["is"] = [v.formed, [q.formed for q in v.slots] if g else None]    # added after the freeze: for the names in slots
        if at == "commit": out(["stop", at])
        m.events.append(ev)
        return v
    # an activation: T its text, env binder -> cell, order of binding does not matter for any amount
    def end(m, env, b): m.drop(env.pop(b))
    def bind(m, env, b, cell, scope_reads):
        env[b] = cell
        if m.last and b not in scope_reads: m.end(env, b)
    def ev(m, T, env, e, after):
        """Evaluates site e and returns the CELL of its result, or ("jump", cells)."""
        f, d = T.sites[e], T.name; t = f[0]
        if t == "local":
            b = f[1]; v = m.cells[env[b]]
            k = m.hold(m.event(d, e, "local", 1, 0, 0, lambda: v))
            if m.last and b not in after: m.end(env, b)
            return k
        if t == "literal": return m.hold(m.event(d, e, "literal", 1, 0, 0, lambda: m.v(f[1])))
        if t == "let":
            b = d + "." + e
            k = m.ev(T, env, f[1], after | T.reads(f[2]))
            m.bind(env, b, k, T.reads(f[2]))
            r = m.ev(T, env, f[2], after)
            if not isinstance(r, tuple) and b in env: m.end(env, b)
            return r
        if t == "case_of":
            m.visit(d, e)
            later = [b for b in T.kids(e)[1:]]
            s = m.ev(T, env, f[1], after.union(*(T.reads(b) for b in later)))
            v = m.cells[s]; b = None
            if v.kind == "c" and v.x[:2] == (f[2], m.count_of(f[2])):
                hit = [i for i, (j, _) in enumerate(f[3]) if j == v.x[2]]
                if hit: body = f[3][hit[0]][1]; b = "%s.%s.b%d" % (d, e, hit[0]); k = m.hold(v.slots[0]); m.tick("branch")
                else: body = f[4]; m.tick("else")
                m.drop(s); keep = after | T.reads(body)
            else: body = None; k = m.hold(NONE); m.drop(s); keep = after; m.tick("no case")
            if m.last:
                for q in [q for q in env if q not in keep]: m.end(env, q)
            if body is None: return k
            if b: m.bind(env, b, k, T.reads(body))
            r = m.ev(T, env, body, after)
            if not isinstance(r, tuple) and b in env: m.end(env, b)
            return r
        kids = T.kids(e); cells = []
        for i, c in enumerate(kids):
            rest = after.union(*(T.reads(x) for x in kids[i + 1:]))
            if c in kids[i + 1:]: rest = rest - (T.inner(c) - frozenset(env)); m.tick("child twice")
            cells.append(m.ev(T, env, c, rest))
        vs = [m.cells[c] for c in cells]
        if t == "call":
            D = m.defs[f[1]]; jump = e in T.jumps
            m.event(d, e, "jump" if jump else "call", 1, 0, 0 if jump else D.room, lambda: None)
            if jump: m.tick("jump"); return ("jump", cells)
            m.R += D.room; m.tick("call below %d" % min(m.depth, 9))
            return m.activation(D, cells)
        if t == "tuple": n = 1 + len(vs); q = (n + sum(map(h, vs)), n, lambda: m.new("t", None, vs, n))
        elif t == "case": q = (h(vs[0]) + 2, 2, lambda: m.new("c", (f[1], m.count_of(f[1]), f[2]), vs, 2))
        elif t == "prim": q = OPS[f[1]](vs[0], vs[1], m.new); t = f[1]
        elif t == "length":
            if vs[0].kind == "t": n = len(vs[0].slots); q = (1 + width(n), width(n), lambda: m.new("n", n, (), width(n)))
            else: q = (1 + h(vs[0]), 0, lambda: NONE)
        elif t == "get":
            a, i = vs
            if a.kind == "t" and i.kind == "n": q = (2 + width(i.x), 0, lambda: a.slots[i.x] if i.x < len(a.slots) else NONE)
            else: q = (1 + h(a) + h(i), 0, lambda: NONE)
        k = m.hold(m.event(d, e, t, q[0], q[1], q[1], q[2], q[3] if len(q) > 3 else None))
        for c in cells: m.drop(c)
        return k
    def count_of(m, name):
        return {"option": 2, "order": 3, "truth": 2}.get(name) or dict(map(tuple, m.doc.get("declarations", [])))[name]
    depth = 0
    def activation(m, T, cells):
        """The arguments are in cells, the Commit has been, R already has the room. A chain of jumps is a loop here."""
        m.depth += 1
        while True:
            env, d = {}, T.d
            if "root" in d:
                body = d["root"]
                for p, c in zip(d["parameters"], cells): m.bind(env, T.name + "." + p, c, T.reads(body))
            else:
                vs = [m.cells[c] for c in cells]; found = None
                for n, rule in enumerate(d["rules"]):
                    got = {}
                    if all(m.match(p, v, got) for p, v in zip(rule["patterns"], vs)): found = n; break
                if found is None:
                    m.tick("no rule"); raise End(["unmatched", T.name, [show(v) for v in vs]])
                m.tick("rule %d" % min(found, 3)); body = rule["body"]
                new = {"%s.r%d.%s" % (T.name, n, x): m.hold(v) for x, v in got.items()}
                if m.last: [m.drop(c) for c in cells]
                else: env.update({("parameter", i): c for i, c in enumerate(cells)})
                for b, c in new.items(): m.bind(env, b, c, T.reads(body))
            r = m.ev(T, env, body, frozenset())
            if m.last and isinstance(r, tuple): assert not env, "a binding is left at a jump"
            for b in list(env): m.end(env, b)
            if not isinstance(r, tuple): break
            cells = r[1]
        m.R -= T.room; m.depth -= 1
        return r
    def match(m, p, v, got):
        if p[0] == "var": got[p[1]] = v; return True
        _, name, j, q = p
        if v.kind != "c" or v.x != (name, m.count_of(name), j): return False
        w = v.slots[0]
        return m.match(q[0], w, got) if q else w.kind == "t" and not w.slots
    def run(m):
        T = m.defs[m.doc["program"]["entry"]]
        try:
            k = m.hold(m.v(m.doc["admissions"][m.doc["offered"][0]]))
            m.event(T.name, "entry", "entry", 1, 0, T.room, lambda: None)
            m.R += T.room
            r = m.activation(T, [k])
            end = ["returned", show(m.cells[r])]
            assert m.R == 0 and list(m.cells) == [r]
        except End as x: end = x.args[0]
        return {"events": m.events, "end": end, "largest": m.largest, "stats": m.stats}

def run(doc, rule):
    if any(a not in doc["grant"] for a in "WCL"): return {"events": [], "end": ["missing-required-grant"], "largest": 0, "stats": {}}
    return Machine(doc, rule).run()
