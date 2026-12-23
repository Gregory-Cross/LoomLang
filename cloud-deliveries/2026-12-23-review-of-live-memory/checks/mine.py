"""The reviewer's own evaluator, written from text/EDITION.md. V is found by walking from all holders at every check;
nothing is kept as a running sum, so it can't share a counting fault with the patched evaluator."""
class Stop(Exception): pass
class Jump:
    def __init__(self, args): self.args = args
def bits(x): return max(1, x.bit_length())

class Run:
    def __init__(self, doc, hold_check=True):
        self.doc = doc; g = doc["grant"]
        self.events = []; self.lines = []; self.end = None; self.result = None; self.largest = 0
        self.missing = [k for k in "WCL" if k not in g]
        if self.missing: self.end = "missing-grant"; return
        self.W, self.C, self.L = g["W"], g["C"], g["L"]
        self.val = {}
        for l, c in doc["pool"].items():
            if isinstance(c, int): self.val[l] = ("nat", c)
            elif c[0] == "natural": self.val[l] = ("nat", sum(1 << i for i, b in enumerate(c[2]) if b == "1"))
            elif c[0] == "tuple": self.val[l] = ("tuple", tuple(c[1]))
            else: self.val[l] = ("case", c[1], c[2], c[3], c[4])
        self.empty, self.none = doc["builtin_pool"]
        self.defs = doc["program"]["definitions"]
        self.cost = {}                    # formed name -> cost
        self.k = 0; self.hold = []        # holders: every entry is one reference in one place
        self.open = []                    # rooms of the open activations
        self.visit = {}; self.acts = 0; self.commits = 0; self.w = self.c = 0
        self.rooms = {}; self.worst_places = None
        s = doc["context"]["schedule"]
        self.sched = None if isinstance(s, str) else (tuple(s["selection"]), s["after"])
        try:
            entry = doc["program"]["entry"]; d = self.defs[entry]
            v = doc["admissions"][doc["offered"][0]]
            self.event(entry, "entry", "entry", None, 1, 0, opens=entry, structural=True)
            self.hold.append(v)
            self.result = self.body(entry, [v], self.room(entry))
            self.end = "return"
        except Stop as e: self.end = e.args[0]
    # rooms, L-c
    def room(self, name):
        if name in self.rooms: return self.rooms[name]
        d = self.defs[name]; memo = {}
        def r(e):
            if e in memo: return memo[e]
            f = d["sites"][e]; t = f[0]
            if t in ("local", "literal"): n = 1
            elif t == "let": n = max(r(f[1]), 1 + r(f[2]))
            elif t == "case_of":
                n = max([r(f[1])] + [1 + r(b) for _, b in f[3]] + ([r(f[4])] if f[4] is not None else []))
            else: n = max([1] + [i + r(c) for i, c in enumerate(self.children(f))])
            memo[e] = n; return n
        def vs(p): return 1 if p[0] == "var" else sum(vs(q) for q in p[3])
        if "root" in d: b = r(d["root"])
        else: b = max([0] + [sum(vs(p) for p in u["patterns"]) + r(u["body"]) for u in d["rules"]])
        self.rooms[name] = 1 + len(d["parameters"]) + b
        return self.rooms[name]
    @staticmethod
    def children(f):
        t = f[0]
        if t == "tuple": return f[1]
        if t in ("call", "prim"): return f[2]
        if t == "case": return [f[3]]
        if t == "length": return [f[1]]
        if t == "get": return [f[1], f[2]]
        raise AssertionError(f)
    def V(self):
        seen = set(); todo = list(self.hold); n = 0
        while todo:
            x = todo.pop()
            if x in seen: continue
            seen.add(x); v = self.val[x]
            n += self.cost.get(x, 0)
            if v[0] == "tuple": todo += v[1]
            elif v[0] == "case": todo.append(v[4])
        return n
    def h(self, x):
        v = self.val[x]; return bits(v[1]) if v[0] == "nat" else 1
    # one priced event, L-d and L-f. c may be 0; make() gives the content of a formed value.
    def event(self, d, o, kind, act, w, c, operands=(), opens=None, make=None, arith=False, structural=False):
        v = self.visit[(d, o)] = self.visit.get((d, o), 0) + 1
        R = sum(self.open)
        # PROOFS 4, looked at before every event
        slack = R - len(self.open) - len(self.hold)
        self.worst_places = slack if self.worst_places is None else min(self.worst_places, slack)
        g = c if make else (self.room(opens) if opens else 0)
        V = self.V() if g else None
        ev = dict(site=(d, o, v), kind=kind, activation=act, operands=list(operands), before=(self.W, self.C), live=None, req=(w, c))
        self.events.append(ev)
        here = self.sched and self.sched[0] == (d, o, v) and self.sched[1]
        if here == "before-quote": ev["out"] = "stop:before-quote"; raise Stop("before-quote")
        if w > self.W: ev["out"] = "refused:work"; raise Stop("work")
        if c > self.C: ev["out"] = "refused:construction"; raise Stop("construction")
        if g:
            a = V + R + g
            ev["live"] = dict(affordable=a <= self.L, deficit=max(0, a - self.L), growth=g, limit=self.L, rooms=R, values=V)
            if a > self.L: ev["out"] = "refused:live"; raise Stop("live")
        if here == "hold": ev["out"] = "stop:hold"; raise Stop("hold")
        self.W -= w; self.C -= c; self.w += w; self.c += c; self.commits += 1
        if g: self.largest = max(self.largest, V + R + g)
        x = None
        if make:
            self.k += 1; x = ("formed", self.k); self.val[x] = make; self.cost[x] = c
            self.hold.append(x)
        if kind in ("entry", "call"): self.acts += 1
        if opens: self.open.append(g)
        ev["result"] = x; ev["out"] = "commit"
        if here == "commit": ev["out"] = "stop:commit"; raise Stop("commit")
        return x
    def drop(self, n, top):
        """the operands go, the result stays"""
        if n: del self.hold[len(self.hold) - n - top:len(self.hold) - top]
    def body(self, name, args, room):
        """The activation(s) of one ordinary call: args are held as the parameters, on top of self.hold."""
        base = len(self.hold) - len(args)
        while True:
            d = self.defs[name]; act = self.acts; env = {}
            if "root" in d:
                for p, a in zip(d["parameters"], args): env[name + "." + p] = a
                e = d["root"]
            else:
                e = None
                for n, u in enumerate(d["rules"]):
                    b = []
                    if all(self.match(p, a, b) for p, a in zip(u["patterns"], args)):
                        for x, a in b: env["%s.r%d.%s" % (name, n, x)] = a; self.hold.append(a)
                        e = u["body"]; self.lines.append(("rule", name, "matched", n)); break
                if e is None: self.lines.append(("rule", name, "unmatched", None)); raise Stop("no-rule")
            r = self.ev(name, e, env, act, True)
            if isinstance(r, Jump):
                k = len(r.args); assert self.hold[len(self.hold) - k:] == r.args or not k
                del self.hold[base:len(self.hold) - k]; args = r.args; continue
            del self.hold[base:-1]; self.open.pop(); return r
    def match(self, p, a, b):
        if p[0] == "var": b.append((p[1], a)); return True
        v = self.val[a]
        if v[0] != "case" or v[1] != p[1] or v[3] != p[2]: return False
        if not p[3]: return self.val[v[4]] == ("tuple", ())
        return self.match(p[3][0], v[4], b)
    def ev(self, d, o, env, act, whole):
        """leaves exactly one more holder: the result"""
        f = self.defs[d]["sites"][o]; t = f[0]
        if t == "local": self.event(d, o, "local", act, 1, 0); self.hold.append(env[f[1]]); return env[f[1]]
        if t == "literal": self.event(d, o, "literal", act, 1, 0); self.hold.append(f[1]); return f[1]
        if t == "let":
            a = self.ev(d, f[1], env, act, False); self.lines.append(("let", d + "." + o, a))
            r = self.ev(d, f[2], {**env, d + "." + o: a}, act, whole)
            if not isinstance(r, Jump): self.drop(1, 1)
            return r
        if t == "case_of":
            s = self.ev(d, f[1], env, act, False); v = self.val[s]
            if v[0] == "case" and v[1] == f[2]:
                for n, (j, b) in enumerate(f[3]):
                    if j == v[3]:
                        self.hold[-1] = v[4]; self.lines.append(("select", d + "." + o, "branch", n))
                        r = self.ev(d, b, {**env, "%s.%s.b%d" % (d, o, n): v[4]}, act, whole)
                        if not isinstance(r, Jump): self.drop(1, 1)
                        return r
                self.hold.pop(); self.lines.append(("select", d + "." + o, "else", None))
                return self.ev(d, f[4], env, act, whole)
            self.hold[-1] = self.none; self.lines.append(("select", d + "." + o, "Q-CaseNone", None)); return self.none
        xs = [self.ev(d, c, env, act, False) for c in self.children(f)]; n = len(xs)
        if t == "call":
            g = f[1]; jump = whole and g == d
            try: self.event(d, o, "call", act, 1, 0, xs, opens=None if jump else g)
            except Stop as e:
                if e.args[0] in ("work", "live") and "rules" in self.defs[g]: self.lines.append(("rule", g, "unreached", e.args[0]))
                raise
            if jump: return Jump(xs)
            return self.body(g, xs, None)
        vs = [self.val[x] for x in xs]; hs = sum(self.h(x) for x in xs)
        def wrong(w=None):
            self.event(d, o, f[1] if t == "prim" else t, act, 1 + hs if w is None else w, 0, xs)
            self.hold.append(self.none); self.drop(n, 1); return self.none
        if t == "tuple": x = self.event(d, o, "tuple", act, 1 + n + hs, 1 + n, xs, make=("tuple", tuple(xs)))
        elif t == "case":
            cnt = {"option": 2, "order": 3, "truth": 2, **dict(map(tuple, self.doc["declarations"]))}[f[1]]
            x = self.event(d, o, "case", act, hs + 2, 2, xs, make=("case", f[1], cnt, f[2], xs[0]))
        elif t == "length":
            if vs[0][0] != "tuple": return wrong()
            j = len(vs[0][1]); x = self.event(d, o, "length", act, 1 + bits(j), bits(j), xs, make=("nat", j))
        elif t == "get":
            if vs[0][0] != "tuple" or vs[1][0] != "nat": return wrong()
            i = vs[1][1]
            if i >= len(vs[0][1]): return wrong(2 + bits(i))
            self.event(d, o, "get", act, 2 + bits(i), 0, xs); r = vs[0][1][i]
            self.hold.append(r); self.drop(n, 1); return r
        else:
            if vs[0][0] != "nat" or vs[1][0] != "nat": return wrong()
            p, q = vs[0][1], vs[1][1]; a, b = bits(p), bits(q); m = max(a, b); z = bits(2 * (a + b + 2))
            if f[1] == "add": s = p + q; x = self.event(d, o, "add", act, a + b + m + 1 + 4 * z + 2 * (m + 1), bits(s), xs, make=("nat", s), arith=True)
            elif f[1] == "sub": s = max(0, p - q); x = self.event(d, o, "sub", act, a + b + a + 4 * z + 2 * (m + 1), bits(s), xs, make=("nat", s), arith=True)
            else:
                j = 0 if p < q else 1 if p == q else 2
                x = self.event(d, o, "compare", act, a + b + 3 + 4 * z + 1 + (2 * m if a == b else 0), 2, xs, make=("case", "order", 3, j, self.empty))
        self.drop(n, 1); return x
    def show(self, x, budget=20000):
        v = self.val[x]
        if v[0] == "nat": return str(v[1])
        if v[0] == "tuple": return "⟨" + ",".join(self.show(y) for y in v[1]) + "⟩"
        return "%s.%d(%s)" % (v[1], v[3], self.show(v[4]))
