"""Which numbers of a Loom program stay below 2^63, and by which reason. No run is made here: it reads the start document alone.
Two passes: which kinds of value can stand at each place (sets of makers), then an upper bound for the numbers at each place.
Reasons: A the program alone; B with the numbers and the shape of the input; C with the allowance too; D none (the bound is not below LIMIT).
The one rule that uses the allowance: along the history of one value each sum is a paid event of its own and costs at least 24 work, so
a value in a cycle in which only sums with ONE operand of that cycle make it larger is at most start + (W/24) * (largest other operand)."""
import json, sys
sys.setrecursionlimit(100000)
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
LIMIT = 1 << 63; DEEP = 10; TOP = None
N, O, Z, E = ("N",), ("O",), ("Z",), ("E",)

def pool_reader(doc):
    pool, done = doc["pool"], {}
    def get(k):
        if k in done: return done[k]
        v = pool.get(k) if k in pool else {"empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"]}[k]
        if isinstance(v, int): r = v
        elif v[0] == "natural": r = int(v[2][::-1], 2)
        elif v[0] == "tuple": r = ("t", [get(x) for x in v[1]])
        else: r = ("c", v[1], v[3], get(v[4]))
        done[k] = r; return r
    return get

class Bounds:
    def __init__(self, doc):
        self.doc, self.defs, self.lit = doc, doc["program"]["definitions"], pool_reader(doc)
        self.input = self.lit(doc["admissions"][doc["offered"][0]]); self.W = doc["grant"]["W"]
        self.kinds, self.flow, self.shape, self.reached = {}, {}, {}, set()
        self.binder = {}                                       # name read by a local -> its place
        for d, x in self.defs.items():
            for p in x.get("parameters", []): self.binder[d + "." + p] = ("P", d, p)
        self.pattern_names()
        while True:
            self.changed = False; self.call(self.doc["program"]["entry"]); self.todo = [d for d in list(self.live)]
            for d in self.todo: self.body(d)
            if not self.changed: break
        self.solve()
    live = None
    def pattern_names(self):
        self.live = {}
        self.add(("P", self.doc["program"]["entry"], self.defs[self.doc["program"]["entry"]]["parameters"][0]), {("I", ())})
        self.edge(("P", self.doc["program"]["entry"], self.defs[self.doc["program"]["entry"]]["parameters"][0]), ("input", ()))
    # --- kinds
    def add(self, var, atoms):
        s = self.kinds.setdefault(var, set())
        new = set()
        for a in atoms:
            if a[0] == "I": new |= self.look(a[1])
            else: new.add(a)
        if not new <= s: s |= new; self.changed = True
    def look(self, path):
        """What stands in the input at this path: kinds, and the largest number."""
        if path not in self.shape:
            if len(path) > DEEP: path = ("**",)
            if path in self.shape: return self.shape[path][0]
            def objects(path):
                if path == ("**",):
                    out, stack, seen = [], [self.input], set()
                    while stack:
                        v = stack.pop()
                        if id(v) in seen: continue
                        seen.add(id(v)); out.append(v)
                        if not isinstance(v, int): stack += v[1] if v[0] == "t" else [v[3]]
                    return out
                if not path: return [self.input]
                up = self.objs[path[:-1]] if path[:-1] in self.objs else objects(path[:-1]); k = path[-1]; out, seen = [], set()
                for v in up:
                    if isinstance(v, int): continue
                    if v[0] == "t" and k != "!": got = v[1] if k == "*" else v[1][k:k + 1]
                    elif v[0] == "c" and k != "*" and isinstance(k, str) and k == "!%s.%d" % (v[1], v[2]): got = [v[3]]
                    else: got = []
                    for g in got:
                        if id(g) not in seen or isinstance(g, int): seen.add(id(g)); out.append(g)
                return out
            self.objs = getattr(self, "objs", {}); o = self.objs[path] = objects(path); atoms = set(); m, l = 0, 0
            for v in o:
                if isinstance(v, int): atoms.add(N); m = max(m, v)
                elif v[0] == "t": atoms.add(("It", path)); l = max(l, len(v[1]))
                else: atoms.add(("Ic", path, v[1], v[2]))
            self.shape[path] = (atoms, m, l)
        return self.shape[path][0]
    def edge(self, var, e): self.flow.setdefault(var, set()).add(e)
    def copy(self, var, src): self.add(var, self.kinds.get(src, ())); self.edge(var, ("copy", src))
    def call(self, d): 
        if d not in self.live: self.live[d] = 1; self.changed = True
    def body(self, d):
        x = self.defs[d]
        if "rules" in x:
            for i, r in enumerate(x["rules"]):
                ok = [self.match(d, i, p, ("P", d, j)) for j, p in enumerate(r["patterns"])]
                if all(ok): self.site(d, r["body"], ("R", d))
        else: self.site(d, x["root"], ("R", d))
    def match(self, d, i, p, src):
        if p[0] == "var": v = self.binder["%s.r%d.%s" % (d, i, p[1])] = ("B", d, i, p[1]); self.copy(v, src); return True
        inner = ("M", src, p[1], p[2]); hit = self.payload(src, p[1], p[2], inner)
        return hit and (self.match(d, i, p[3][0], inner) if p[3] else True)
    def payload(self, src, choice, alt, to):
        hit = False
        for a in list(self.kinds.get(src, ())):
            if a[0] == "C" and a[2:] == (choice, alt): self.copy(to, ("F", a[1], 0)); hit = True
            elif a == O and choice == "order": self.add(to, {E}); hit = True
            elif a == Z and (choice, alt) == ("option", 0): self.add(to, {E}); hit = True
            elif a[0] == "Ic" and a[2:] == (choice, alt):
                q = self.key(a[1] + ("!%s.%d" % (choice, alt),)); self.add(to, {("I", q)}); self.edge(to, ("input", q)); hit = True
        return hit
    def key(self, path): return ("**",) if len(path) > DEEP or path[:1] == ("**",) else path
    def site(self, d, k, to=None):
        e, me = self.defs[d]["sites"][k], ("S", d, k); op = e[0]; self.reached.add((d, k)); kids = lambda *ks: [self.site(d, c) for c in ks]
        if op == "local": self.copy(me, self.binder[e[1]])
        elif op == "literal":
            v = self.lit(e[1]); self.literal(me, v)
        elif op == "let": self.binder[d + "." + k] = ("L", d, k); self.copy(("L", d, k), self.site(d, e[1])); self.copy(me, self.site(d, e[2]))
        elif op == "case_of":
            s = self.site(d, e[1]); miss = False; arms = {n: (i, b) for i, (n, b) in enumerate(e[3])}
            for a in list(self.kinds.get(s, ())):
                t = a[2:] if a[0] in ("C", "Ic") else None
                if a == O and e[2] == "order": miss |= any(n not in arms for n in range(3)); continue
                if a == Z and e[2] == "option": t = ("option", 0)
                if t is None or t[0] != e[2]: self.add(me, {Z}); continue
                miss |= t[1] not in arms
            for n, (i, b) in arms.items():
                v = self.binder["%s.%s.b%d" % (d, k, i)] = ("A", d, k, i)
                if self.payload(s, e[2], n, v): self.copy(me, self.site(d, b))
            if miss:
                if e[4] is None: self.add(me, {Z})
                else: self.copy(me, self.site(d, e[4]))
        elif op == "call":
            t, a = e[1], kids(*e[2]); x = self.defs[t]; self.call(t)
            for j, s in enumerate(a): self.copy(("P", t, x["parameters"][j]) if "root" in x else ("P", t, j), s)
            self.copy(me, ("R", t))
        elif op == "tuple":
            for j, s in enumerate(kids(*e[1])): self.copy(("F", d + "." + k, j), s)
            self.add(me, {("T", d + "." + k, len(e[1]))} if e[1] else {E})
        elif op == "case": self.copy(("F", d + "." + k, 0), self.site(d, e[3])); self.add(me, {("C", d + "." + k, e[1], e[2])})
        elif op == "length":
            for a in list(self.kinds.get(self.site(d, e[1]), ())):
                if a[0] == "T": self.add(me, {N}); self.edge(me, ("const", a[2]))
                elif a == E: self.add(me, {N}); self.edge(me, ("const", 0))
                elif a[0] == "It": self.add(me, {N}); self.edge(me, ("length", a[1]))
                else: self.add(me, {Z})
        elif op == "get":
            s, i = kids(*e[1:3]); c = self.defs[d]["sites"][e[2]]; c = self.lit(c[1]) if c[0] == "literal" else None
            if any(a != N for a in self.kinds.get(i, ())): self.add(me, {Z})
            for a in list(self.kinds.get(s, ())):
                if a[0] == "T":
                    for j in range(a[2]):
                        if c is None or c == j: self.copy(me, ("F", a[1], j))
                    if c is None or c >= a[2]: self.add(me, {Z})
                elif a[0] == "It":
                    q = self.key(a[1] + ("*" if c is None else c,)); self.add(me, {("I", q)}); self.edge(me, ("input", q)); self.add(me, {Z})
                else: self.add(me, {Z})
        else:
            l, r = kids(*e[2]) if op == "prim" else (None, None); f = e[1]; kl, kr = self.kinds.get(l, set()), self.kinds.get(r, set())
            if kl - {N} or kr - {N}: self.add(me, {Z})
            if N in kl and N in kr:
                if f == "compare": self.add(me, {O})
                elif f == "divmod":
                    for j, g in enumerate(("quot", "rest")): v = ("F", d + "." + k, j); self.add(v, {N}); self.edge(v, (g, l, r))
                    self.add(me, {("T", d + "." + k, 2)})
                else: self.add(me, {N}); self.edge(me, (f, l, r))
        if to: self.copy(to, me)
        return me
    def literal(self, me, v):
        if isinstance(v, int): self.add(me, {N}); self.edge(me, ("const", v))
        elif v[0] == "t" and not v[1]: self.add(me, {E})
        elif v[0] == "t":
            key = "lit:%d" % id(v); self.add(me, {("T", key, len(v[1]))})
            for j, w in enumerate(v[1]): self.literal(("F", key, j), w)
        else: key = "lit:%d" % id(v); self.add(me, {("C", key, v[1], v[2])}); self.literal(("F", key, 0), v[3])
    # --- bounds: ub[var] = (number or TOP, reasons used)
    def solve(self):
        g = {v: {u for e in es for u in e[1:] if isinstance(u, tuple) and e[0] not in ("input", "length")} for v, es in self.flow.items()}
        order, low, num, stack, on, comp = [], {}, {}, [], set(), []
        def tarjan(v):                                          # iterative
            work = [(v, iter(g.get(v, ())))]; num[v] = low[v] = len(num); stack.append(v); on.add(v)
            while work:
                v, it = work[-1]
                for u in it:
                    if u not in num: num[u] = low[u] = len(num); stack.append(u); on.add(u); work.append((u, iter(g.get(u, ())))); break
                    if u in on: low[v] = min(low[v], num[u])
                else:
                    work.pop()
                    if work: low[work[-1][0]] = min(low[work[-1][0]], low[v])
                    if low[v] == num[v]:
                        c = []
                        while True:
                            u = stack.pop(); on.discard(u); c.append(u)
                            if u == v: break
                        comp.append(c)
        for v in list(g):
            if v not in num: tarjan(v)
        self.ub = {}; ub = lambda v: self.ub.get(v, (-1, frozenset()))   # -1: no number ever stands there
        for c in comp:
            S = set(c); base, deps, inc, incdeps, rounds, top = -1, frozenset(), 0, frozenset(), False, False; cycle = len(c) > 1 or c[0] in g.get(c[0], ())
            def take(x, dep):
                nonlocal base, deps, top
                if x is TOP: top = True; deps |= dep
                elif x > base: base = x
                deps |= dep if x is not TOP and x >= 0 else frozenset()
            for v in c:
                for e in self.flow.get(v, ()):
                    op = e[0]
                    if op == "const": take(e[1], frozenset()); continue
                    if op == "input": self.look(e[1]); take(self.shape[e[1]][1], frozenset("M")); continue
                    if op == "length": take(self.shape[e[1]][2], frozenset("M")); continue
                    if op == "copy":
                        if e[1] not in S: take(*ub(e[1]))
                        continue
                    l, r = e[1:]; il, ir = l in S, r in S; (a, da), (b, db) = ub(l), ub(r); d2 = da | db
                    if not (il or ir) and (a == -1 or b == -1): continue
                    if op == "add":
                        if il and ir: top = True
                        elif il or ir:
                            x, dx = (b, db) if il else (a, da)
                            if x is TOP: top = True
                            else: inc = max(inc, x); incdeps |= dx
                        else: take(TOP if a is TOP or b is TOP else a + b, d2)
                    elif op in ("sub", "shr", "quot"):
                        if not il: take(a, da)
                    elif op == "rest":                                  # below the divisor, and never above the dividend
                        if not ir and b is not TOP and (il or a is TOP or b <= a): take(max(b, 0), db)
                        elif not il: take(a, da)
                    elif op == "and":
                        if il and ir: pass
                        elif il: take(b, db) if b is not TOP else None
                        elif ir: take(a, da) if a is not TOP else None
                        else: take(b, db) if a is TOP or b is not TOP and b < a else take(a, da)
                    elif op in ("or", "xor"):
                        if il or ir:
                            rounds = True
                            if not il: take(a, da)
                            if not ir: take(b, db)
                        else: take(TOP if a is TOP or b is TOP else (1 << max(a.bit_length(), b.bit_length())) - 1, d2)
                    elif op == "mul":
                        if il or ir:
                            x = b if il else a
                            if il and ir or x is TOP or x > 1: top = True
                        else: take(0 if 0 in (a, b) else TOP if a is TOP or b is TOP else a * b, d2)
                    elif op == "shl":
                        if il or ir: top = True
                        else: take(TOP if a is TOP or b is TOP or b > 4096 else a << b, d2)
            if inc and rounds: top = True
            if not top and inc and cycle: base += inc * (self.W // 24); deps |= incdeps | {"W"}
            if not top and rounds: base = (1 << max(base, 0).bit_length()) - 1
            for v in c: self.ub[v] = (TOP if top else base, deps)
    def small(self, v): x = self.ub.get(v, (-1, 0))[0]; return x is not TOP and x < LIMIT
    def reason(self, v):
        x, d = self.ub.get(v, (-1, frozenset()))
        return "D" if x is TOP or x >= LIMIT else "C" if "W" in d else "B" if "M" in d else "A"
if __name__ == "__main__":
    for p in sys.argv[1:]:
        b = Bounds(json.load(open(p))); print("==", p, "W", b.W)
        for d, x in b.defs.items():
            for k, e in x["sites"].items():
                v = ("S", d, k)
                if (d, k) in b.reached and (e[0] in ("prim", "length") and e[1] != "compare"):
                    u = b.ub.get(v, ("?",))[0]; print("  %s.%s %s %s %s" % (d, k, e[1] if e[0] == "prim" else e[0], b.reason(v), "none" if u is None else u if u == "?" else "2^%.1f" % (len(bin(max(u, 1))) - 3)))
                    if e[1] == "divmod": print("     ", [(b.reason(("F", d + "." + k, j))) for j in (0, 1)])
