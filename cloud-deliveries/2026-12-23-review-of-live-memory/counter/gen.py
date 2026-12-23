"""Draws start documents. Author: the reviewer. Every draw is fixed by its seed."""
import random
CHOICES = {"option": 2, "order": 3, "truth": 2, "c": 3}

def draw_pool(r):
    pool = {"z": ["natural", 1, "0"], "i": ["natural", 1, "1"], "ii": ["natural", 2, "01"], "e": ["tuple", []]}
    def add(name, v):
        for k, w in pool.items():
            if w == v: return k
        pool[name] = v; return name
    for j in range(r.randint(1, 3)):
        n = r.choice([3, 4, 5, 6, 7, 9, 200, r.getrandbits(40) | 1 << 39])
        s = bin(n)[2:][::-1]; add("n%d" % j, ["natural", len(s), s])
    if "n0" not in pool: raise ValueError
    for j in range(r.randint(1, 4)):
        ks = list(pool)
        if r.random() < .6: add("t%d" % j, ["tuple", [r.choice(ks) for _ in range(r.randint(1, 3))]])
        else:
            c = r.choice(list(CHOICES)); add("k%d" % j, ["case", c, CHOICES[c], r.randrange(CHOICES[c]), r.choice(ks)])
    add("none", ["case", "option", 2, 0, "e"])
    return pool

class Def:
    def __init__(self, r, name, arity, arities, pool, ruled):
        self.r, self.name, self.arities, self.pool = r, name, arities, pool
        self.sites, self.params = {}, ["p%d" % i for i in range(arity)]
        if ruled:
            self.rules = []
            for n in range(r.randint(1, 3)):
                pats, scope, vs = [], [], 0
                last = r.random() < .5 and n > 0
                for _ in range(arity):
                    x = "v%d" % vs
                    if last or r.random() < .5:
                        pats.append(["var", x]); scope.append("%s.r%d.%s" % (name, n, x)); vs += 1
                    else:
                        c = r.choice(list(CHOICES)); kids = []
                        if r.random() < .6:
                            if r.random() < .3:
                                c2 = r.choice(list(CHOICES)); kids = [["con", c2, r.randrange(CHOICES[c2]), []]]
                            else: kids = [["var", x]]; scope.append("%s.r%d.%s" % (name, n, x)); vs += 1
                        pats.append(["con", c, r.randrange(CHOICES[c]), kids])
                self.rules.append({"patterns": pats, "body": self.expr(scope, 3, True)})
        else:
            scope = ["%s.%s" % (name, p) for p in self.params]
            self.root = self.opening(scope) if name == "main" else self.countdown(scope) if r.random() < .55 else self.expr(scope, 4, True)
            self.rules = None
    def site(self, form, name=None):
        k = name or "s%d" % len(self.sites)
        while k in self.sites: k += "_"
        self.sites[k] = form; return k
    def local(self, b): return self.site(["local", b])
    def lit(self, l): return self.site(["literal", l])
    def opening(self, scope):
        """let .. = .. in let .. = f(..) in expression"""
        r = self.r; inner = scope[:]; lets = []
        for j in range(r.randint(2, 4)):
            if j % 2 or r.random() < .3:
                d = r.choice([n for n in self.arities if n != "main"])
                i = self.site(["call", d, [self.lit(r.choice(["ii", "n0"])) if a == 0 and r.random() < .7 else self.expr(inner, 2, False) for a in range(self.arities[d])]])
            else: i = self.site(["tuple", [self.expr(inner, 2, False) for _ in range(r.randint(1, 3))]])
            l = self.site(0); lets.append((l, i)); inner = inner + ["main.%s" % l]
        body = self.expr(inner, 3, True)
        for l, i in reversed(lets): self.sites[l] = ["let", i, body]; body = l
        return body
    def countdown(self, scope):
        """case compare(p0,1) of 1,2 -> .. self or other(p0-1, ...); the usual loops"""
        s = self.site(["prim", "compare", [self.local(scope[0]), self.lit("i")]])
        me = self.site(None); self.sites[me] = 0
        done = self.expr(scope + [me and "%s.%s.b0" % (self.name, me)], 1, False)
        inner = scope[:]; lets = []
        for _ in range(self.r.randint(0, 2)):
            i = self.expr(inner, 2, False); l = self.site(0); lets.append((l, i)); inner = inner + ["%s.%s" % (self.name, l)]
        less = self.site(["prim", "sub", [self.local(scope[0]), self.lit("i")]])
        args = [less] + [self.expr(inner, 2, False) for _ in scope[1:]]
        call = self.site(["call", self.name, args])
        k = self.r.random()
        body = call
        if k < .2: body = self.site(["tuple", [call, self.local(self.r.choice(inner))]])
        elif k < .35: body = self.site(["prim", "add", [self.local(self.r.choice(inner)), call]])
        for l, i in reversed(lets): self.sites[l] = ["let", i, body]; body = l
        self.sites[me] = ["case_of", s, "order", [[0, done]], body]
        return me
    def expr(self, scope, depth, whole, operand=False):
        r = self.r
        k = r.random()
        if depth <= 0 or k < .15:
            return self.local(r.choice(scope)) if scope and r.random() < .7 else self.lit(r.choice(list(self.pool)))
        if k < .33:
            i = self.expr(scope, depth - 1, False); l = self.site(0)
            self.sites[l] = ["let", i, self.expr(scope + ["%s.%s" % (self.name, l)], depth - 1, whole, operand)]; return l
        if k < .37:
            l = self.site(0); b = "%s.%s" % (self.name, l); i = self.site(["tuple", [self.expr(scope, depth - 1, False)]])
            t = self.site(["tuple", [self.local(b), self.local(b)]]); self.sites[l] = ["let", i, t]; return l
        if k < .48: return self.site(["tuple", [self.expr(scope, depth - 1, False) for _ in range(r.randint(0, 3))]])
        if k < .56:
            c = r.choice(list(CHOICES)); return self.site(["case", c, r.randrange(CHOICES[c]), self.expr(scope, depth - 1, False)])
        if k < .68:
            a = self.expr(scope, depth - 1, False, True)
            b = a if r.random() < .15 else self.expr(scope, depth - 1, False, True)
            return self.site(["prim", r.choice(["add", "sub", "compare"]), [a, b]])
        if k < .72: return self.site(["length", self.expr(scope, depth - 1, False, True)])
        if k < .78: return self.site(["get", self.expr(scope, depth - 1, False, True), self.lit(r.choice(["z", "i", "ii"]))])
        if k < .88 or operand:
            d = self.name if whole and r.random() < .5 else r.choice(list(self.arities))
            return self.site(["call", d, [self.expr(scope, depth - 1, False) for _ in range(self.arities[d])]])
        c = r.choice(list(CHOICES)); me = self.site(0)
        nums = r.sample(range(CHOICES[c]), r.randint(1, CHOICES[c]))
        if r.random() < .5: sub = self.expr(scope, depth - 1, False)
        else: sub = self.site(["case", c, r.choice(nums), self.site(["tuple", [self.expr(scope, depth - 1, False) for _ in range(2)]])])
        br = [[j, self.expr(scope + ["%s.%s.b%d" % (self.name, me, n)], depth - 1, whole)] for n, j in enumerate(nums)]
        other = self.expr(scope, depth - 1, whole) if len(nums) < CHOICES[c] or r.random() < .3 else None
        self.sites[me] = ["case_of", sub, c, br, other]; return me
    def out(self):
        d = {"parameters": self.params, "sites": self.sites}
        if self.rules is None: d["root"] = self.root
        else: d["rules"] = self.rules
        return d

def draw(seed):
    r = random.Random(seed); pool = draw_pool(r)
    names = ["main"] + ["f%d" % i for i in range(r.randint(1, 3))]
    ar = {n: 1 if n == "main" else r.randint(1, 3) for n in names}
    defs = {n: Def(r, n, ar[n], ar, pool, n != "main" and r.random() < .35).out() for n in names}
    return {"pool": pool, "declarations": [["c", 3]], "admissions": {"h": r.choice(list(pool))}, "offered": ["h"],
            "grant": {"W": 500, "C": 100000, "L": 10**6}, "program": {"entry": "main", "definitions": defs}}
