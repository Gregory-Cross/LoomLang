"""Draws programs of edition 3 and runs them on both evaluators. Written for this review from EDITION.md, not from the generator of the pull request.

  python3 -I -B drawn.py PROGRAMS [FIRST]      needs LOOM_RUST and LOOM_REFERENCE

Each program runs with a wide grant first. From the events of that record this file works out itself how every smaller grant must end
(predict). Then: exactly the price (w,c), (w-1,c), (w,c-1), a random grant between, and a stop of the schedule at an event that was
reached, at each of the three boundaries in turn; the observer changes from run to run and selects events that were reached.
"""
import collections, json, multiprocessing, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

BUILT = {"option": 2, "order": 3, "truth": 2}
WIDE = 2500
N, T, X = "N", "T", "X"                                       # a natural, a tuple, anything; any other wish is the name of a choice


class Draw:
    def __init__(self, seed):
        self.r = r = random.Random("review/%s" % seed)
        self.profile = "a3b-pair" if r.random() < .75 else "a3a-pair"
        self.b = self.profile == "a3b-pair"
        self.pool, self.key, self.defs, self.sig = {}, {}, {}, {}
        self.own = {n: r.choice([1, 2, 3, 5, 9, 0]) for n in r.sample(["nat", "list", "Baum", "\u00e4\u00df", "", "\U0001d53d", "a b"], r.randrange(4))}
        self.choices = {**BUILT, **self.own}
        self.big = r.random() < .12

    # ---- the pool: each content once

    def put(self, key, content):
        if key not in self.key:
            self.key[key] = "%s%d" % (self.r.choice("vwx"), len(self.pool))
            self.pool[self.key[key]] = content
        return self.key[key]

    def nat(self, x):
        s = bin(x)[2:][::-1]
        return self.put(x, ["natural", len(s), s] if self.r.random() < .25 else x)

    def number(self):
        r = self.r
        if self.big and r.random() < .5:
            return r.choice([r.getrandbits(r.randrange(600, 5000)), (1 << r.randrange(500, 4000)) - r.randrange(2), 10 ** r.randrange(200, 900)])
        return r.choice([r.randrange(4), r.randrange(20), r.randrange(300), (1 << r.choice([4, 16, 32, 63, 64, 65, 127, 128, 192, 256])) + r.randrange(-1, 2), r.getrandbits(150)])

    def value(self, want, d=3):
        r = self.r
        if want == X or r.random() < .08:
            want = r.choice([N, N, T, *self.choices])
        if want != N and want != T and not self.choices[want]:
            want = T
        if want == N or d == 0:
            return self.nat(self.number())
        if want == T:
            size = r.choice([0, 1, 2, 3, 4, 7, 12])
            f = tuple(self.value(X, d - 1) for _ in range(size))
            return self.put(("t", f), ["tuple", list(f)])
        j = r.randrange(self.choices[want])
        p = self.value(r.choice([X, N, T]), d - 1) if r.random() < .6 else self.empty()
        return self.case(want, j, p)

    def empty(self):
        return self.put(("t", ()), ["tuple", []])

    def case(self, name, j, p):
        return self.put((name, j, p), ["case", name, self.choices[name], j, p])

    # ---- expressions; `scope` holds (written binder, wish), `op` says that no analysis may come out here

    def site(self, form):
        n = "s%d" % len(self.s)
        if self.r.random() < .03:
            n = self.r.choice(["r0", "r1", "b0", "S\u00fc", "x y", "("])
            if n in self.s:
                n = "s%d" % len(self.s)
        self.s[n] = form
        return n

    def ex(self, want, scope, d, op=False):
        r = self.r
        if r.random() < .09:
            want = X
        if want == X:
            want = r.choice([N, T, *self.choices])
        fit = [b for b, k in scope if k == want]
        if d <= 0:
            if fit and r.random() < .8:
                return self.site(["local", r.choice(fit)])
            if scope and r.random() < .35:
                return self.site(["local", r.choice(scope)[0]])
            return self.site(["literal", self.value(want, 2)])
        ways = ["let", "leaf"]
        calls = [f for f, (_, k) in self.sig.items() if k == want]
        ways += ["call"] * (4 if calls else 0) + ["analysis"] * (4 if self.b and not op else 0)
        ways += ["num"] * 5 if want == N else ["get", "tuple", "tuple", "tuple"] if want == T else ["make"] * 3 + ["get"]
        if want == "order":
            ways += ["compare"] * 5
        w = r.choice(ways)
        d -= 1
        if w == "leaf":
            return self.ex(want, scope, 0, op)
        if w == "let":
            n = self.site(None)
            k = r.choice([N, T, X, *self.choices])
            i = self.ex(k, scope, d)
            self.s[n] = ["let", i, self.ex(want, scope + [(self.d + "." + n, k)] * 2, d, op)]
            return n
        if w == "call":
            f = r.choice(calls)
            return self.site(["call", f, [self.ex(k, scope, d) for k in self.sig[f][0]]])
        if w == "num":
            w = r.choice(["add", "add", "sub", "sub", "length", "get"])
        if w in ("add", "sub", "compare"):
            a = self.ex(N, scope, d, True)
            return self.site(["prim", w, [a, a if r.random() < .12 else self.ex(N, scope, d, True)]])
        if w == "length":
            return self.site(["length", self.ex(T, scope, d, True)])
        if w == "get":
            return self.site(["get", self.ex(T, scope, d, True), self.site(["literal", self.nat(r.choice([0, 0, 1, 1, 2, 3, 6, 11, 1 << 70]))]) if r.random() < .8 else self.ex(X, scope, d, True)])
        if w == "tuple":
            return self.site(["tuple", [self.ex(X, scope, d) for _ in range(r.choice([0, 1, 2, 3, 5]))]])
        if w == "make":
            if not self.choices[want]:
                return self.ex(T, scope, d, op)
            return self.site(["case", want, r.randrange(self.choices[want]), self.ex(X, scope, d)])
        # an analysis
        of = r.choice([*self.choices, "option", "order"])
        n = self.site(None)
        sub = self.ex(of if r.random() < .85 else X, scope, d)
        js = list(range(self.choices[of]))
        r.shuffle(js)
        js = js[: r.randrange(len(js) + 1)]
        arms = [[j, self.ex(want, scope + [("%s.%s.b%d" % (self.d, n, i), X)], d)] for i, j in enumerate(js)]
        rest = self.ex(want, scope, d) if len(js) < self.choices[of] or r.random() < .15 else None
        self.s[n] = ["case_of", sub, of, arms, rest]
        return n

    # ---- definitions

    def begin(self, name, kinds):
        self.d, self.s = name, {}
        self.ps = self.r.sample(["p", "q", "u", "\u00f1", "k", "r7", "z"], len(kinds))
        return [(name + "." + p, k) for p, k in zip(self.ps, kinds)]

    def end(self, **body):
        self.defs[self.d] = {"parameters": self.ps, "sites": self.s, **body}

    def pattern(self, k, d, i, names, scope):
        r = self.r
        can = [n for n in self.choices if self.choices[n]]
        if d == 0 or k in (N, T) and r.random() < .8 or r.random() < .3:
            x = names.pop()
            scope.append(("%s.r%d.%s" % (self.d, i, x), k))
            return ["var", x]
        n = k if k in can else r.choice(can)
        j = r.randrange(self.choices[n])
        return ["con", n, j, [self.pattern(X, d - 1, i, names, scope)] if r.random() < .5 else []]

    def random_def(self, name, kinds, want, top=False):
        r = self.r
        scope = self.begin(name, kinds)
        if self.b and not top and r.random() < .55:
            rules = []
            for i in range(r.randrange(1, 6)):
                names, inner = ["b0", "b1", "x", "y", "entry", "p", "o", "m"], []
                sure = r.random() < .2
                heads = [self.pattern(k, 0 if sure else 5, i, names, inner) for k in kinds]
                rules.append({"patterns": heads, "body": self.ex(want, inner, r.randrange(3))})
            self.end(rules=rules)
        else:
            self.end(root=self.ex(want, scope, r.randrange(2, 5)))
        self.sig[name] = (kinds, want)

    def lit(self, x):
        return self.site(["literal", self.nat(x)])

    def loc(self, b):
        return self.site(["local", b])

    def recursion(self, name, partner):
        """A recursion that ends: by numbers, nested, in a jump, over two definitions, or over a list by rules."""
        r = self.r
        way = r.choice(["sum", "tree", "jump", "pair", "list", "peel"])
        if way in ("sum", "tree", "jump"):
            sc = self.begin(name, [N, N])
            n, a = sc[0][0], sc[1][0]
            less = lambda k: self.site(["prim", "sub", [self.loc(n), self.lit(k)]])
            again = lambda k, acc: self.site(["call", name, [less(k), acc]])
            if way == "sum":
                go = self.site(["prim", r.choice(["add", "sub"]), r.choice([lambda: [self.loc(n), again(1, self.loc(a))], lambda: [again(1, self.loc(a)), self.loc(n)]])()])
            elif way == "tree":
                go = self.site(["prim", "add", [again(1, self.loc(a)), again(2, self.loc(a))]])
            else:
                x = self.loc(a)
                step = r.choice([lambda: self.site(["prim", "add", [x, x]]), lambda: self.site(["tuple", [x, self.loc(n)]]), lambda: self.site(["prim", "sub", [x, self.loc(n)]])])()
                go = again(1, step)
                if r.random() < .4:
                    m = self.site(None)
                    self.s[m] = ["let", self.ex(X, sc, 1), go]
                    go = m
            test = self.site(["prim", "compare", [self.loc(n), self.lit(0)]])
            self.end(root=self.site(["case_of", test, "order", [[2, go]], self.loc(a)]))
            self.sig[name] = ([N, N], N)
            return [self.nat(r.randrange(1, {"sum": 28, "tree": 6, "jump": 26}[way])), self.nat(self.number())]
        big = [n for n, k in self.choices.items() if k > 1 and n != "order"]
        ch = r.choice(big)
        j, k = r.sample(range(self.choices[ch]), 2)
        v = self.case(ch, j, self.empty())
        if way == "list":
            for _ in range(r.randrange(14)):
                v = self.case(ch, k, self.put(("t", (self.nat(self.number()), v)), ["tuple", [self.nat(self.number()), v]]) if False else self.pair(v))
            self.begin(name, [ch, N])
            x, a = "%s.r1.x" % name, "%s.r1.a" % name
            part = lambda i: self.site(["get", self.loc(x), self.lit(i)])
            if r.random() < .5:
                go = self.site(["prim", "add", [part(0), self.site(["call", name, [part(1), self.loc(a)]])]])
            else:
                go = self.site(["call", name, [part(1), self.site(["prim", r.choice(["add", "sub"]), [self.loc(a), part(0)]])]])
            self.end(rules=[{"patterns": [["con", ch, j, []], ["var", "a"]], "body": self.loc("%s.r0.a" % name)}, {"patterns": [["con", ch, k, [["var", "x"]]], ["var", "a"]], "body": go}])
        else:                                                 # cases inside each other, taken off several at a time, or over two definitions
            for _ in range(r.randrange(22)):
                v = self.case(ch, k, v)
            depth = r.choice([1, 2, 5, 7])
            other = partner if way == "pair" and partner else name
            for me, to in ([name, other], [other, name])[: 2 if other != name else 1]:
                self.begin(me, [ch, N])
                pat = ["var", "x"]
                for _ in range(depth):
                    pat = ["con", ch, k, [pat]]
                step = self.site(["prim", "add", [self.loc("%s.r0.a" % me), self.lit(1)]])
                go = self.site(["call", to, [self.loc("%s.r0.x" % me), step]])
                rules = [{"patterns": [pat, ["var", "a"]], "body": go}, {"patterns": [["con", ch, j, []], ["var", "a"]], "body": self.loc("%s.r1.a" % me)}]
                if r.random() < .6:
                    rules.append({"patterns": [["var", "y"], ["var", "a"]], "body": self.site(["tuple", [self.loc("%s.r2.a" % me), self.loc("%s.r2.y" % me)]])})
                self.end(rules=rules)
                self.sig[me] = ([ch, N], N)
        self.sig[name] = ([ch, N], N)
        return [v, self.nat(self.number())]

    def pair(self, v):
        f = (self.nat(self.number()), v)
        return self.put(("t", f), ["tuple", list(f)])

    def document(self):
        r = self.r
        names = r.sample(["main", "f", "g", "h", "\u00f8", "r0", "entry"], r.randrange(2, 6))
        top = names.pop()
        ready = None
        while names:
            n = names.pop()
            if self.b and r.random() < .35:
                partner = names.pop() if names and r.random() < .5 else None
                args = self.recursion(n, partner)
                ready = (n, args)
                if partner and partner not in self.defs:
                    names.append(partner)
            else:
                kinds = [r.choice([N, N, T, X, *self.choices]) for _ in range(r.choice([1, 1, 2, 2, 3, 6]))]
                if r.random() < .06:
                    self.sig[n] = (kinds, N)                      # a call of itself that nothing bounds
                self.random_def(n, kinds, r.choice([N, T, *self.choices]))
        kind = r.choice([N, T, *self.choices])
        if ready and r.random() < .7:
            sc = self.begin(top, [kind])
            call = self.site(["call", ready[0], [self.site(["literal", a]) for a in ready[1]]])
            if r.random() < .5:
                m = self.site(None)
                self.s[m] = ["let", call, self.ex(X, sc + [("%s.%s" % (top, m), N)] * 3, 2)]
                call = m
            self.end(root=call)
        else:
            self.random_def(top, [kind], r.choice([N, T, *self.choices]), True)
        offered = self.value(kind)
        roots = [self.empty(), self.case("option", 0, self.empty())] if r.random() < .5 else []
        own = [[n, k] for n, k in self.own.items()]
        return {
            "admissions": {"in": offered}, "batch": "drawn", "builtin_pool": roots,
            "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": self.profile},
                        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
            "declarations": dict(own) if r.random() < .3 else own, "grant": {"W": WIDE, "C": WIDE}, "offered": ["in"], "pool": self.pool,
            "program": {"definitions": dict(r.sample(list(self.defs.items()), len(self.defs))), "entry": top}, "selection": [top, "entry", 1], "start": "s"}


def predict(events, whole, w, k):
    """How the same program ends with the grant (w,k): events are (work, construction) of the paid ones in their order."""
    a = b = 0
    for x, y in events:
        if a + x > w:
            return "work", a, b, None
        if b + y > k:
            return "construction", a, b, None
        a, b = a + x, b + y
    return whole[1:5]


def judge(seed):
    r = random.Random("grants/%s" % seed)
    d = Draw(seed).document()
    text = c.pack(d)
    seen, faults = collections.Counter(), []

    def both(title, d, observer, due=None):
        t = c.pack(d)
        theirs, record = c.reference(t, observer, True)
        ours = c.rust(t, observer)
        seen["%s: %s" % (title, " ".join(map(str, theirs[:2 if theirs[0] != "report" else 1])) if theirs[0] != "none" else "NOT COMPARED")] += 1
        if theirs[0] != "none" and json.dumps(ours) != json.dumps(theirs) or due and theirs[1:5] != due:
            faults.append((seed, title, observer, t.decode(), str(ours)[:400], str(theirs)[:400], str(due)[:300]))
        return theirs, record

    whole, record = both("wide", d, r.choice(["ordinary", "linked-exact"]))
    if whole[0] != "run":
        return text, False, seen, faults, {}
    rows = [x for x in c.lines(record)]
    events = [x for x in rows if x["kind"] == "private-event"]
    paid = [tuple(e["event_debit"]) for e in events if e["debit_attempted"]]
    steps = collections.Counter()
    for x in rows:
        if x["kind"] == "private-structure":
            what = x["transition"]
            steps[what + (" " + (x["selection"] if type(x["selection"]) is str else x["selection"]["kind"]) if "selection" in x else "")] += 1
        elif x["kind"] == "private-event" and x["debit_attempted"]:
            wrong = '"wrong-kind"' in json.dumps(x["fragments"])
            far = any(f.get("in_range") is False for f in x["fragments"])
            steps[x["event"] + (" wrong kind" if wrong else " outside" if far else "")] += 1
    w, k = whole[2:4]
    target = lambda: (lambda e: [e["definition"], e["occurrence"], e["visit"]])(r.choice(events[-r.choice([1, 4, 1000]):]))
    turn = seed % 2
    ends = whole[1] in ("result", "failure")
    grants = [("exact", w, k), ("one work less", w - 1, k)] + ([("one construction less", w, k - 1)] if k else []) if ends else []
    grants.append(("between", r.randrange(w + 1), r.randrange(k + 1) if r.random() < .5 else WIDE))
    for i, (title, a, b) in enumerate(grants):
        if a < 0:
            continue
        d["grant"], d["selection"] = {"W": a, "C": b}, target()
        both(title, d, ("ordinary", "linked-exact")[(i + turn) % 2], predict(paid, whole, a, b) if ends else None)
    d["grant"], d["selection"] = r.choice([{"W": w, "C": k}, {"W": WIDE, "C": WIDE}]), target()
    after = ("before-quote", "hold", "commit")[seed % 3]
    d["context"]["schedule"] = {"selection": target(), "after": after, "cause": "Strom \u00fc"}
    both("stop " + after, d, "linked-exact")
    return text, True, seen, faults, steps


def main():
    count, first = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen, steps, texts, entered, faults = collections.Counter(), collections.Counter(), set(), 0, []
    with multiprocessing.Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for text, ok, s, f, st in pool.imap_unordered(judge, range(first, first + count), 8):
            faults += f
            seen += s
            if text not in texts:
                entered += ok
                texts.add(text)
            steps.update(st)
    print("seeds %d to %d: %d different programs, %d of them entered; %d runs on each evaluator" % (first, first + count - 1, len(texts), entered, sum(seen.values())))
    for k, v in sorted(seen.items()):
        print("%7d  %s" % (v, k))
    print("steps of the wide runs:", ", ".join("%s %d" % x for x in sorted(steps.items())))
    print("differences or wrong predictions:", len(faults))
    for f in sorted(faults, key=lambda f: len(f[3]))[:5]:
        print("\n".join(map(str, f)), "\n")
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
