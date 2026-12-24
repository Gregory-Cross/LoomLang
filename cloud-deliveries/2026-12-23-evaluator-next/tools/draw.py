"""Draws start documents of edition 3, and changes kept ones of the older editions.   python3 -I -B draw.py SEED COUNT STARTS.jsonl > drawn.jsonl
Of the drawn: two thirds are whole programs whose places are all in scope, each with a random grant, so that many stop somewhere; a sixth have a planned stop;
a sixth have a fault. Names repeat, are nearly equal, or have letters outside ASCII; numbers lie around 2^30, 2^60, 2^62 and powers of ten."""
import copy, json, random, sys
sys.set_int_max_str_digits(0)
R = random.Random(int(sys.argv[1])); COUNT = int(sys.argv[2])
NAMES = ["a", "A", "b", "x", "x1", "x12", "site", "Site", "abcdefgh1", "abcdefgh2", "abcdefgh12", "n014912", "n034610", "n005881", "n079659", "~", "/", "~1", "~0", "a b", " ", "\u007f", "\u00e9", "e\u0301", "\u6570", "\U0001d54a", "main", "entry2", "option", "0", "00", "w" * 70 + "1", "w" * 70 + "2", "'", "`", "{", "r0", "r1", "b0", "b1"]
EDGE = [0, 1, 2, 3, 5, 7, 2**29, 2**30, 2**31, 2**59, 2**60, 2**61, 2**62, 2**63, 2**64, 2**90, 10**9, 10**18, 10**27, 7 * 10**27]


def number():
    return R.choice([R.randrange(9), R.randrange(9), max(0, R.choice(EDGE) + R.randrange(-2, 3)), R.getrandbits(R.randrange(1, 200))])


class Program:
    def __init__(self):
        self.pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}; self.values = {"e": (), "none": ("option", 0, ())}
        for j in range(12): self.entry(number())
        self.small = {}
        for j in range(12):
            self.small[j] = next((k for k, v in self.values.items() if v == j and not isinstance(v, bool)), None) or self.entry(j)
        for _ in range(R.randrange(4)):
            parts = [R.choice(list(self.values)) for _ in range(R.choice([1, 2, 7, 9, 12]))]
            self.entry(tuple(self.values[p] for p in parts), ["tuple", parts])
        for _ in range(R.randrange(3)):
            p = R.choice(list(self.values)); n = R.randrange(3)
            self.entry(("ch", n, self.values[p]), ["case", "ch", 3, n, p])
        self.defs, self.arity, names = {}, {}, R.sample(NAMES, 4)
        self.order = names[:R.randrange(1, 5)]
        for d in reversed(self.order):
            self.definition(d, d == self.order[0])

    def entry(self, value, form=None):
        for k, v in self.values.items():
            if v == value: return k
        k = "v%d" % len(self.pool) if R.random() < .8 else R.choice(NAMES) + str(len(self.pool))
        self.pool[k] = value if form is None else form; self.values[k] = value
        return k

    def definition(self, d, entry):
        self.d, self.sites, self.left = d, {}, R.choice([4, 9, 20, 45]); self.free = [n for n in NAMES if n != "entry"]; R.shuffle(self.free)
        self.params = [self.name() for _ in range(1 if entry else R.randrange(1, 4))]; scope = [d + "." + p for p in self.params]
        if not entry and R.random() < .3:
            rules = []
            for j in range(R.randrange(1, 4)):
                pats, inner = [], []
                for q in range(len(self.params)):
                    if R.random() < .5: pats.append(["var", "q%d" % q]); inner.append("%s.r%d.q%d" % (d, j, q))
                    elif R.random() < .5: pats.append(["con", "option", 1, [["var", "q%d" % q]]]); inner.append("%s.r%d.q%d" % (d, j, q))
                    else: pats.append(["con", *R.choice([("option", 0), ("ch", 2), ("order", 1)]), [["var", "q%d" % q]]]); inner.append("%s.r%d.q%d" % (d, j, q))
                rules.append(dict(patterns=pats, body=self.expression(inner, 2)))
            self.defs[d] = dict(parameters=self.params, rules=rules, sites=self.sites)
        else:
            root = self.expression(scope, 5); self.defs[d] = dict(parameters=self.params, root=root, sites=self.sites)
        items = list(self.sites.items()); R.shuffle(items); self.defs[d]["sites"] = dict(items); self.arity[d] = len(self.params)

    def name(self):
        return self.free.pop() if self.free and R.random() < .7 else "s%d" % (len(self.sites) + R.randrange(10**6))

    def operand(self, scope):
        """a place that may stand under prim, get and length: no analysis there"""
        return self.expression(scope, 1, live=True)

    def expression(self, scope, depth, live=False):
        s = self.name(); self.left -= 1; self.sites[s] = None
        kinds = ["local", "local", "literal"] if depth <= 0 or self.left <= 0 else ["local", "literal", "add", "sub", "compare", "get", "get", "length", "tuple", "tuple", "case", "let", "let"] + ["call"] * 3 * bool(self.arity) + ["case_of"] * 2 * (not live)
        k = R.choice(kinds); sub = lambda: self.expression(scope, depth - 1)
        if k == "local": form = ["local", R.choice(scope)] if scope else ["literal", "e"]
        elif k == "literal": form = ["literal", R.choice(list(self.pool))]
        elif k in ("add", "sub", "compare"): form = ["prim", k, [self.operand(scope), self.operand(scope)]]
        elif k == "get":
            index = self.name(); self.sites[index] = ["literal", self.small[R.choice([0, 0, 1, 1, 2, 6, 7, 8, 11])]]; form = ["get", self.operand(scope), index]
        elif k == "length": form = ["length", self.operand(scope)]
        elif k == "tuple": form = ["tuple", [sub() for _ in range(R.choice([0, 1, 2, 3, 7, 9]))]]
        elif k == "case": c, n = R.choice([("option", 2), ("ch", 3), ("order", 3)]); form = ["case", c, R.randrange(n), sub()]
        elif k == "let": form = ["let", sub(), self.expression(scope + [self.d + "." + s], depth - 1, live)]
        elif k == "call": d = R.choice(list(self.arity)); form = ["call", d, [sub() for _ in range(self.arity[d])]]
        else:
            c, n = R.choice([("option", 2), ("ch", 3), ("order", 3)]); some = R.sample(range(n), R.randrange(1, n + 1)); subject = sub()
            form = ["case_of", subject, c, [[j, self.expression(scope + ["%s.%s.b%d" % (self.d, s, j)], depth - 1)] for j in some], sub() if len(some) < n or R.random() < .2 else None]
        self.sites[s] = form
        return s

    def document(self):
        entry = self.order[0]; W = R.choice([R.randrange(12), R.randrange(60), R.randrange(400), 10**6, 2**62 - 1, 10**27 + 5]); C = R.choice([R.randrange(4), R.randrange(200), 10**6, 2**62, 10**27])
        d = R.choice(list(self.defs)); place = [d, R.choice([*self.defs[d]["sites"], "entry"]) if d == entry else R.choice(list(self.defs[d]["sites"])), R.choice([1, 1, 1, 2])]
        return dict(batch=R.choice(NAMES), start=R.choice(NAMES), context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P",
                    schedule="no-external-interruption", scope="serial-root"), pool=self.pool, admissions={"h": R.choice(list(self.pool))}, offered=["h"], grant=dict(W=W, C=C), declarations=[["ch", 3]],
                    program=dict(entry=entry, definitions=dict(R.sample(list(self.defs.items()), len(self.defs)))), selection=place if R.random() < .5 else [entry, "entry", 1], builtin_pool=R.choice([[], ["none"], ["e", "none"]]))


def fault(d):
    """One change somewhere: a member goes, a text becomes another name, a number moves, or a value of another kind stands there."""
    spots = []

    def walk(x):
        for k in (list(x) if isinstance(x, dict) else range(len(x))):
            spots.append((x, k))
            if isinstance(x[k], (dict, list)): walk(x[k])
    walk(d); x, k = R.choice(spots); v = x[k]
    if R.random() < .15: del x[k]
    elif isinstance(v, str): x[k] = R.choice(NAMES + ["a3a-pair", "a3b-pari", "a2-pair", "K1"])
    elif isinstance(v, int): x[k] = R.choice([v + 1, max(0, v - 1), number()])
    else: x[k] = R.choice([[], {}, None, 0, "", [v], copy.deepcopy(v) * 2 if isinstance(v, list) else {}])
    return d


kept = [json.loads(l)[1] for l in open(sys.argv[3], encoding="utf-8")]; kept = [t for t in kept if len(t) < 60000 and '"a3b-pair"' not in t]
for j in range(COUNT):
    if j % 5 == 4:
        d = json.loads(R.choice(kept))
        if R.random() < .6 and isinstance(d.get("grant"), dict): d["grant"] = dict(W=R.randrange(40), C=R.randrange(20))
        if R.random() < .5: d = fault(d)
        name = "older-%d" % j
    else:
        d = Program().document(); name = "drawn-%d" % j; r = R.random()
        if r < 1 / 6: q = R.choice(list(d["program"]["definitions"])); d["context"]["schedule"] = dict(selection=[q, R.choice([*d["program"]["definitions"][q]["sites"]]), R.choice([1, 1, 2])], after=R.choice(["before-quote", "hold", "commit"]), cause=R.choice(["timer", "\u00e9"])); d["grant"] = dict(W=10**6, C=10**6)
        elif r < 1 / 3: d = fault(d)
    print(json.dumps([name, json.dumps(d, ensure_ascii=False, separators=(",", ":"))], ensure_ascii=False))
