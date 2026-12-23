"""Draws whole start documents of a4-live. draw(seed) gives a document without grant; the same seed gives the same one.
Four kinds: free programs, loops and recursions that carry formed values, chains of names with analyses, and definitions by rules that take
values apart. The draw leans to what the two rules differ in: names that are read late, in one branch, in an argument, by both
runs of a shared child, or never."""
import random
from run import start
CHOICE = {"option": 2, "order": 3, "truth": 2, "k": 3}


class Draw:
    def __init__(self, seed):
        self.r = r = random.Random(seed)
        self.kind = seed % 4
        self.pool = {"zero": 0, "one": 1, "two": 2, "n": r.choice([3, 4, 6]), "big": r.getrandbits(r.choice([9, 40, 90])) + 7}
        self.pool |= {"empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"], "pair": ["tuple", ["one", "big"]],
                      "some": ["case", "option", 2, 1, "big"], "some2": ["case", "option", 2, 1, "some"], "k2": ["case", "k", 3, 2, "pair"]}
        self.sig = {"main": 1, "f": r.choice([1, 2, 3])}
        for g in "gh"[:r.randint(0, 2)]: self.sig[g] = r.randint(1, 2)
        self.ruled = {d for d in self.sig if d != "main" and r.random() < (.85 if self.kind == 3 else .35)}
        if self.kind == 1: self.ruled.discard("f")
        self.defs = {d: self.definition(d) for d in self.sig}
        self.input = r.choice(["n", "two"] if self.kind == 1 else ["n", "n", "big", "some", "some2", "pair", "one"])

    def add(self, form):
        name = f"n{len(self.sites)}"; self.sites[name] = form; return name

    def definition(self, d):
        self.d, self.sites = d, {}; r = self.r; ps = [f"p{i}" for i in range(self.sig[d])]
        if d in self.ruled:
            rules = []
            for i in range(r.randint(1, 3)):
                self.vars = []; pats = [self.pattern(r.randint(0, 2) if i < 2 else 0) for _ in ps]
                rules.append({"patterns": pats, "body": self.site([(f"{d}.r{i}.{v}", 0) for v in self.vars], r.randint(2, 4), True)})
            if r.random() < .75:
                self.vars = []; pats = [self.pattern(0) for _ in ps]; i = len(rules)
                rules.append({"patterns": pats, "body": self.site([(f"{d}.r{i}.{v}", 0) for v in self.vars], r.randint(1, 3), True)})
            return {"parameters": ps, "rules": rules, "sites": self.sites}
        scope = [(f"{d}.{p}", 0) for p in ps]
        if self.kind == 1 and d == "f": root = self.loop(scope)
        elif self.kind == 1 and d == "main":    # so that the loop is reached: added after two faults at jumps went unnoticed
            root = self.add(["call", "f", [self.add(["local", scope[0][0]])] + [self.site(scope, 1, False) for _ in range(self.sig["f"] - 1)]])
        elif self.kind == 2: root = self.chain(scope, r.randint(2, 6))
        else: root = self.site(scope, r.randint(2, 5), True)
        return {"parameters": ps, "root": root, "sites": self.sites}

    def pattern(self, depth):
        r = self.r
        if depth == 0 or r.random() < .25:
            self.vars.append(f"v{len(self.vars)}"); return ["var", self.vars[-1]]
        c = r.choice(["option", "option", "order", "k"]); j = r.randrange(CHOICE[c])
        return ["con", c, j, [] if r.random() < .3 else [self.pattern(depth - 1)]]

    def local(self, scope):
        r = self.r
        if scope and r.random() < .85: return self.add(["local", r.choice(scope if r.random() < .6 else scope[-2:])[0]])
        return self.add(["literal", r.choice(list(self.pool))])

    def loop(self, scope):
        """n goes down, the other parameters carry what is formed; the jump stands below lets and a branch."""
        r, d = self.r, self.d; n = scope[0][0]; a = self.add(None)
        zero = lambda: self.add(["literal", "zero"])
        test = self.add(["prim", "compare", [self.add(["local", n]), zero()]])
        end = self.site(scope, r.randint(0, 2), True)
        inner = scope + ([(f"{d}.{a}.b1", 0)] if (bound := r.random() < .5) else [])
        lets = [self.add(None) for _ in range(r.randint(0, 3))]; outer = inner; inits = []
        for l in lets:
            inits.append(self.site(outer, r.randint(1, 2), False, False)); outer = outer + [(f"{d}.{l}", 0)]
        down = self.add(["prim", "sub", [self.add(["local", n]), self.add(["literal", "one"])]])
        body = self.add(["call", d, [down] + [self.site(outer, r.randint(0, 2), False) for _ in scope[1:]]])
        if (y := r.random()) < .2: body = self.add(["prim", "add", [body, self.local(outer)] if r.random() < .5 else [self.local(outer), body]])
        elif y < .4:         # a call that waits: added after the fault "operand-call-is-jump" went unnoticed
            l = self.add(None); self.sites[l] = ["let", body, self.site(outer + [(f"{d}.{l}", 0)], 2, False)]; body = l
        for l, i in zip(reversed(lets), reversed(inits)): self.sites[l] = ["let", i, body]; body = l
        self.sites[a] = ["case_of", test, "order", [[1, end]] + ([[2, body]] if bound else []), self.local(scope) if bound else body]
        return a

    def chain(self, scope, n):
        if n == 0: return self.site(scope, 2, True)
        l = self.add(None); i = self.site(scope, self.r.randint(1, 2), False)
        self.sites[l] = ["let", i, self.chain(scope + [(f"{self.d}.{l}", 0)], n - 1)]; return l

    def site(self, scope, depth, whole, analysis=True):
        r, d = self.r, self.d
        if depth <= 0: return self.local(scope)
        x = r.random(); sub = lambda **k: self.site(scope, depth - 1, k.get("whole", False), k.get("analysis", True))
        if x < .22:
            l = self.add(None); i = sub()
            self.sites[l] = ["let", i, self.site(scope + [(f"{d}.{l}", 0)], depth - 1, whole, analysis)]; return l
        if x < .42 and analysis:
            a = self.add(None); c = r.choice(["option", "option", "order", "k"]); js = list(range(CHOICE[c])); r.shuffle(js)
            full = r.random() < .4; js = js if full else js[:r.randint(0, CHOICE[c] - 1)]; s = sub()
            branches = [[j, self.site(scope + [(f"{d}.{a}.b{i}", 0)], depth - 1, whole)] for i, j in enumerate(js)]
            self.sites[a] = ["case_of", s, c, branches, sub(whole=whole) if not full or r.random() < .2 else None]; return a
        if x < .54:
            later = [g for g in self.sig if g > d or d == "main" and g != "main"]
            if later or r.random() < .15:
                g = r.choice(later or list(self.sig)); return self.add(["call", g, [sub() for _ in range(self.sig[g])]])
        if x < .72: return self.add(["tuple", [sub() for _ in range(r.randint(0, 3))]])
        if x < .80: c = r.choice(list(CHOICE)); return self.add(["case", c, r.randrange(CHOICE[c]), sub()])
        if x < .93:
            a = sub(analysis=False); return self.add(["prim", r.choice(["add", "add", "sub", "compare"]), [a, a if r.random() < .35 else sub(analysis=False)]])
        if x < .96: return self.add(["length", sub(analysis=False)])
        return self.add(["get", sub(analysis=False), sub(analysis=False)])

    def document(self, grant, schedule=None):
        return start(self.pool, self.input, self.defs, grant, [["k", 3]], schedule)


def grants(r, w, c, n):
    """Grants around what a run needs, given what it paid and its largest amount."""
    big = {"W": w + 50, "C": c + 50, "L": n + 50}
    yield {"W": w, "C": c, "L": n}
    yield big | {"L": max(0, n - 1)}
    yield big | {"L": r.randint(0, max(0, n - 1))}
    yield big | {"L": r.randint(0, max(0, n - 1))}
    yield big | {"W": r.randint(0, max(0, w - 1))}
    yield big | {"C": r.randint(0, max(0, c - 1))}
    yield {"W": r.randint(0, w), "C": r.randint(0, c), "L": r.randint(0, n)}
