"""Draw start documents of profile trial-integers.   draw.py COUNT SEED > starts.jsonl
Each drawn program is written five times or more: with ample grant, and later (compare.py) at its price, one below on each
axis, at a cut inside, and with a stop from outside. This file draws the programs only; it knows no price and no answer."""
import json, random, sys

BIN = ("iadd", "isub", "imul", "idivmod", "icompare")
UN = ("ineg", "iabs")
OLD = ("add", "sub", "mul", "divmod", "compare", "shl", "shr", "and", "or", "xor")

class Draw:
    def __init__(self, r): self.r = r; self.pool = {}; self.back = {}; self.n = 0

    def label(self, v):
        """A pool entry for a spelled value; equal contents get one label."""
        key = json.dumps(self.content(v))
        if key not in self.back: self.back[key] = f"v{len(self.pool)}"; self.pool[self.back[key]] = v
        return self.back[key]
    def content(self, v):
        if isinstance(v, int): return v
        if v[0] == "natural": return int(v[2][::-1], 2)
        if v[0] == "negative": return -(v[1] if len(v) == 2 else int(v[2][::-1], 2))
        return v
    def number(self):
        r = self.r; k = r.random()
        w = r.choice((1, 1, 2, 2, 3, 3, 4, 5, 6)) if k < .85 else r.randrange(7, 40) if k < .97 else r.randrange(60, 200)
        m = r.randrange(1 << w)
        if r.random() < .25: m = r.choice(((1 << w) - 1, 1 << w, (1 << w) + 1, 0, 1))
        s = bin(m)[2:][::-1]
        if m and r.random() < .55: return ["negative", len(s), s] if r.random() < .5 else ["negative", m]
        return ["natural", len(s), s] if r.random() < .3 else m
    def value(self, depth=0):
        r = self.r; k = r.random()
        if k < .8 or depth > 2: return self.label(self.number())
        if k < .93: return self.label(["tuple", [self.value(depth + 1) for _ in range(r.randrange(4))]])
        name, count = r.choice((("option", 2), ("order", 3), ("truth", 2), ("undefined", 1), ("c", 3)))
        inner = self.label(["tuple", []]) if r.random() < .5 else self.value(depth + 1)
        return self.label(["case", name, count, r.randrange(count), inner])

    def site(self, node): self.n += 1; k = f"s{self.n}"; self.sites[k] = node; return k
    def leaf(self, scope):
        if scope and self.r.random() < .55: return self.site(["local", self.r.choice(scope)])
        return self.site(["literal", self.value() if self.r.random() < .12 else self.label(self.number())])
    def expr(self, scope, depth, operand=False):
        r = self.r; k = r.random()
        if depth <= 0 or k < .1: return self.leaf(scope)
        sub = lambda op=False, s=scope: self.expr(s, depth - 1, op)
        if k < .56:
            op = r.choice(BIN + ("idivmod",)); a = sub(True)
            return self.site(["prim", op, [a, a if r.random() < .05 else sub(True)]])
        if k < .64: return self.site(["prim", r.choice(UN), [sub(True)]])
        if k < .72: a = sub(True); return self.site(["prim", r.choice(OLD), [a, sub(True)]])
        if k < .77: return self.site(["get", sub(True), sub(True)])
        if k < .79: return self.site(["length", sub(True)])
        if k < .84: return self.site(["tuple", [sub() for _ in range(r.randrange(4))]])
        if k < .87:
            name, count = r.choice((("option", 2), ("order", 3), ("undefined", 1), ("c", 3)))
            return self.site(["case", name, r.randrange(count), sub()])
        if k < .93 and self.callees: c, n = r.choice(self.callees); return self.site(["call", c, [sub() for _ in range(n)]])
        if operand: return self.leaf(scope)                       # no analysis below an operation, nor a let that ends in one
        self.n += 1; me = f"s{self.n}"; full = f"{self.d}.{me}"
        if k < .965:
            a = sub(); self.sites[me] = None; self.sites[me] = ["let", a, sub(False, scope + [full])]; return me
        name, count = r.choice((("order", 3), ("order", 3), ("undefined", 1), ("option", 2), ("c", 3)))
        subject = sub()
        if name == "order" and r.random() < .7: a = sub(True); self.drop(subject); subject = self.site(["prim", r.choice(("icompare", "compare")), [a, sub(True)]])
        if name == "undefined" and r.random() < .7: a = sub(True); self.drop(subject); subject = self.site(["prim", "idivmod", [a, sub(True)]])
        cases = r.sample(range(count), r.randrange(0, count + 1))
        arms = [[j, sub(False, scope + [f"{full}.b{i}"])] for i, j in enumerate(cases)]
        other = sub() if len(cases) < count or r.random() < .2 else None
        self.sites[me] = ["case_of", subject, name, arms, other]; return me
    def drop(self, s):
        node = self.sites.pop(s)
        kids = {"prim": lambda: set(node[2]), "tuple": lambda: node[1], "call": lambda: node[2], "get": lambda: node[1:], "length": lambda: node[1:],
                "let": lambda: node[1:], "case": lambda: [node[3]], "case_of": lambda: [node[1]] + [b for _, b in node[3]] + ([node[4]] if node[4] else [])}
        for k in kids.get(node[0], lambda: [])(): self.drop(k)

    def program(self, name):
        r = self.r; defs = {}; self.callees = []
        for i in range(r.choice((0, 0, 1, 1, 2))):
            self.d = f"f{i}"; self.sites = {}; n = r.randrange(1, 3); ps = [f"p{j}" for j in range(n)]
            if r.random() < .5:
                rules = []
                for q in range(r.randrange(1, 4)):
                    pats, vs = [], []
                    for j in range(n):
                        if r.random() < .5: pats.append(["var", f"x{j}"]); vs.append(f"{self.d}.r{q}.x{j}")
                        else:
                            c, count = r.choice((("undefined", 1), ("order", 3), ("option", 2), ("c", 3))); kid = []
                            if r.random() < .5: kid = [["var", f"x{j}"]]; vs.append(f"{self.d}.r{q}.x{j}")
                            pats.append(["con", c, r.randrange(count), kid])
                    rules.append({"patterns": pats, "body": self.expr(vs, 2)})
                if r.random() < .7: rules.append({"patterns": [["var", f"x{j}"] for j in range(n)], "body": self.expr([f"{self.d}.r{len(rules)}.x{j}" for j in range(n)], 2)})
                defs[self.d] = {"parameters": ps, "rules": rules, "sites": self.sites}
            else: root = self.expr([f"{self.d}.{p}" for p in ps], 2); defs[self.d] = {"parameters": ps, "root": root, "sites": self.sites}
            self.callees.append((self.d, n))
        self.d = "main"; self.sites = {}
        root = self.expr(["main.x"], r.randrange(1, 5)); defs["main"] = {"parameters": ["x"], "root": root, "sites": self.sites}
        given = self.value()
        if r.random() < .15: self.value()
        d = r.choice(list(defs)); s = r.choice(list(defs[d]["sites"])) ; node = defs[d]["sites"][s][0]
        if node in ("let", "case_of"): d, s = "main", "entry"
        return {"batch": "I", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B",
                "descriptors": {"canonical": "K0", "hash": "H0", "profile": "trial-integers"}, "export": "b", "program": "P",
                "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": self.pool, "admissions": {"in": given}, "offered": ["in"],
                "grant": {"W": 1000000, "C": 1000000}, "declarations": [["c", 3]], "program": {"entry": "main", "definitions": defs},
                "selection": [d, s, r.choice((1, 1, 1, 2))], "builtin_pool": r.sample(list(self.pool), min(len(self.pool), r.choice((0, 0, 1))))}

def draw(count, seed):
    r = random.Random(seed)
    for i in range(count): yield Draw(r).program(f"p{i}")

def grid(top):
    """Every integer operation on all operands of magnitude up to top, and up to 40 for a few, one document each."""
    spell = lambda v: v if v >= 0 else ["negative", -v]
    small = range(-top, top + 1); wide = (-40, -33, -32, -31, -17, -16, 15, 16, 24, 31, 32)
    pairs = [(x, y) for x in small for y in small] + [p for x in wide for y in small for p in ((x, y), (y, x))]
    jobs = [(op, x, y) for op in BIN for x, y in pairs] + [(op, x, None) for op in UN for x in (*small, *wide)]
    for i, (op, x, y) in enumerate(jobs):
        pool = {"x": spell(x)}; sites = {"n": ["prim", op, ["a"] if y is None else ["a", "b"]], "a": ["local", "main.p"]}
        if y is not None: pool.setdefault("y" if y != x else "x", spell(y)); sites["b"] = ["literal", "y" if y != x else "x"]
        yield {"batch": "G", "start": f"g{i}", "context": {"admission": "A", "admission_map": "M", "build": "B",
               "descriptors": {"canonical": "K0", "hash": "H0", "profile": "trial-integers"}, "export": "b", "program": "P",
               "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"in": "x"}, "offered": ["in"],
               "grant": {"W": 1000000, "C": 1000000}, "declarations": [], "program": {"entry": "main", "definitions": {"main": {"parameters": ["p"], "root": "n", "sites": sites}}},
               "selection": ["main", "n", 1], "builtin_pool": []}

if __name__ == "__main__":
    for d in draw(int(sys.argv[1]), int(sys.argv[2])): print(json.dumps(d, separators=(",", ":")))
