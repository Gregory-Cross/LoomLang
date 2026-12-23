"""Draw programs and compare the evaluator with alive.py on each, at many grants.

python3 -B draw.py EVALUATOR FIRST COUNT [STOP_AFTER]     a program is fixed by its number

Written without a look at the reader's own draw. Definitions of six kinds: plain, a long loop
by a jump, a recursion that waits, a loop by rules, two definitions in turn, rules that may not fit.
For each program: L large; L just enough and one short; exactly enough of all three;
W and C exactly enough at one operation, a division if there is one, and C one short there; W short with L just enough; C short;
three planned stops, one at each boundary, and one of them again at L just enough and one short.
"""
import collections, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from against import differs, record
from alive import Run
from page_test import start

OPS = ["add", "sub", "mul", "divmod", "divmod", "shl", "shr", "and", "or", "xor", "compare"]


class Draw:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.pool, self.labels, self.defs, self.arity = {"none": ["case", "option", 2, 0, "unit"], "unit": ["tuple", []]}, {}, {}, {}
        self.k = 0
        for n in (0, 1, 2, 3): self.number(n)

    def new(self, letter="s"):
        self.k += 1
        return f"{letter}{self.k}"

    def number(self, n):
        if n not in self.labels: self.labels[n] = f"v{n}"; self.pool[f"v{n}"] = n
        return self.labels[n]

    def put(self, *node):
        name = self.new()
        self.sites[name] = list(node)
        return name

    def lit(self, n): return self.put("literal", self.number(n))

    def num(self, env, k):
        """An expression that is a number most of the time."""
        r, c = self.r, self.r.random()
        nums = [b for b, t in env if t == "n"]
        if k <= 0 or c < .15:
            return self.put("local", r.choice(nums)) if nums and r.random() < .75 else self.lit(r.choice([0, 1, 1, 2, 3, 7, 10, 64, 255, r.getrandbits(r.choice([4, 30, 90]))]))
        if c < .25:
            i, name = self.num(env, k - 1), self.new()
            self.sites[name] = ["let", i, self.num(env + [(f"{self.d}.{name}", "n")], k - 1)]
            return name
        if c < .33: return self.put("length", self.put("tuple", [self.any(env, k - 2) for _ in range(r.randint(0, 3))]))
        if c < .45:
            return self.put("get", self.prim("divmod", env, k - 1), self.lit(r.choice([0, 1, 1, 1, 0, 2])))
        return self.prim(r.choice([o for o in OPS if o not in ("compare", "divmod")]), env, k)

    def prim(self, op, env, k):
        r = self.r
        one = self.num(env, k - 1) if r.random() < .93 else self.operand(env, k - 1)
        if op in ("shl", "shr"): return self.put("prim", op, [one, self.lit(r.choice([0, 1, 2, 5, 9, 17]))]) if r.random() < .85 else self.put("prim", op, [one, one])
        return self.put("prim", op, [one, one if r.random() < .2 else self.num(env, k - 1)])

    def operand(self, env, k):
        """Any value, but no analysis in last place: edition 3 refuses that below an operation."""
        r, c = self.r, self.r.random()
        if k <= 0 or c < .3: return self.put("local", r.choice(env)[0])
        if c < .6: return self.put("tuple", [self.any(env, k - 1) for _ in range(r.randint(0, 3))])
        if c < .8 and self.arity: return self.call(env, k - 1)
        return self.prim(r.choice(OPS), env, k)

    def call(self, env, k, name=None):
        name = name or self.r.choice(list(self.arity))
        return self.put("call", name, [self.num(env, k) if t == "n" else self.any(env, k) for t in self.arity[name]])

    def any(self, env, k):
        r, c = self.r, self.r.random()
        if k <= 0 or c < .1: return self.put("local", r.choice(env)[0]) if r.random() < .8 else self.put("literal", r.choice(list(self.pool)))
        if c < .24: return self.num(env, k)
        if c < .3: return self.prim("divmod", env, k)
        if c < .42: return self.put("tuple", [self.any(env, k - 1) for _ in range(r.randint(0, 3))])
        if c < .5: return self.put("case", *r.choice([("option", 1), ("truth", 0), ("mark", 2)]), self.any(env, k - 1))
        if c < .6: return self.put("get", self.operand(env, k - 1), self.lit(r.randint(0, 2)))
        if c < .72:
            i, name = self.any(env, k - 1), self.new()
            self.sites[name] = ["let", i, self.any(env + [(f"{self.d}.{name}", "a")], k - 1)]
            return name
        if c < .86 and self.arity: return self.call(env, k - 1)
        return self.analysis(env, k)

    def analysis(self, env, k, subject=None, choice=None, arms=None, other=None):
        r, name = self.r, self.new()
        choice = choice or r.choice(["order", "option", "mark"])
        subject = subject or (self.prim("compare", env, k - 1) if choice == "order" else self.put("case", choice, r.randint(0, 1), self.any(env, k - 1)) if r.random() < .8 else self.any(env, k - 1))
        count = {"order": 3, "option": 2, "mark": 3}[choice]
        numbers = r.sample(range(count), r.randint(1, count))
        body = arms or (lambda i, e: self.any(e, k - 1))
        written = [[j, body(i, env + [(f"{self.d}.{name}.b{i}", "a")])] for i, j in enumerate(numbers)] if arms is None else \
            [[1, arms(0, env + [(f"{self.d}.{name}.b0", "a")])]]
        rest = other() if other else self.any(env, k - 1) if len(numbers) < count or r.random() < .3 else None
        self.sites[name] = ["case_of", subject, choice, written, rest]
        return name

    def plain(self, name, types, root):
        self.d, self.sites, parameters = name, {}, [f"p{i}" for i in range(len(types))]
        env = [(f"{name}.{p}", t) for p, t in zip(parameters, types)]
        at = root(env)
        self.defs[name] = {"parameters": parameters, "root": at, "sites": self.sites}

    def down(self, env, types, k, step, target=None):
        """n = 0 gives an end; else a call with less, in last place or inside something."""
        n = env[0][0]
        less = lambda: self.put("prim", "sub", [self.put("local", n), self.lit(1)]) if step == "one" else \
            self.put("prim", "shr", [self.put("local", n), self.lit(1)]) if step == "half" else \
            self.put("get", self.put("prim", "divmod", [self.put("local", n), self.lit(3)]), self.lit(0))
        def again(e): return self.put("call", target or self.d, [less()] + [self.num(e, k) if t == "n" else self.any(e, k) for t in types[1:]])
        return less, again

    def program(self):
        r = self.r
        self.long = False
        for i in range(r.randint(1, 3)):
            name, types = f"f{i}", ["n"] + [r.choice("nna") for _ in range(r.randint(0, 2))]
            kind = r.choices(["plain", "loop", "wait", "rules", "turn", "fit"], [3, 3, 2, 3, 1, 2])[0]
            zero = lambda env: self.put("prim", "compare", [self.put("local", env[0][0]), self.lit(0)])
            if kind == "plain": self.plain(name, types, lambda env: self.any(env, 4))
            elif kind in ("loop", "wait"):
                step = r.choice(["one", "one", "half", "third"])
                def root(env):
                    less, again = self.down(env, types, 2, step)
                    def other():
                        if kind == "loop":
                            if r.random() < .4:                 # a let and a branch are left by the jump
                                init, let = self.any(env, 2), self.new()
                                self.sites[let] = ["let", init, again(env + [(f"{name}.{let}", "a")])]
                                return let
                            return again(env)
                        inner = again(env)
                        return r.choice([lambda: self.put("tuple", [self.any(env, 1), inner]), lambda: self.put("prim", "add", [inner, inner]),
                                         lambda: self.put("prim", "xor", [self.num(env, 1), inner]), lambda: self.put("case", "option", 1, inner)])()
                    return self.analysis(env, 2, zero(env), "order", lambda i, e: self.any(e, 2), other)
                self.plain(name, types, root)
            elif kind == "turn":
                a, b = name, name + "b"
                for d, t in ((a, b), (b, a)):
                    self.plain(d, types, lambda env: self.analysis(env, 2, zero(env), "order", lambda i, e: self.any(e, 1), lambda: self.down(env, types, 1, "one", t)[1](env)))
                self.arity[b] = types
            else:
                self.d, self.sites, rules = name, {}, []
                for k in range(r.randint(1, 3)):
                    env = []
                    def pattern(depth, last):
                        if last or r.random() < .45 or depth > 2:
                            x = f"x{len(env)}"; env.append((f"{name}.r{k}.{x}", "a")); return ["var", x]
                        c, j = r.choice([("option", 1), ("option", 0), ("mark", 2)])
                        return ["con", c, j, [] if r.random() < .2 else [pattern(depth + 1, False)]]
                    heads = [pattern(0, kind == "rules" and k == 2) for _ in types]
                    # a jump on a variable below a constructor goes down
                    if heads[0][0] == "con" and heads[0][3] and heads[0][3][0][0] == "var" and env:
                        body = self.put("call", name, [self.put("local", env[0][0])] + [self.any(env, 2) for _ in types[1:]])
                    else: body = self.any(env, 3) if env else self.lit(k)
                    rules.append({"patterns": heads, "body": body})
                if kind == "rules":
                    env = [(f"{name}.r{len(rules)}.x{i}", "a") for i in range(len(types))]
                    rules.append({"patterns": [["var", f"x{i}"] for i in range(len(types))], "body": self.any(env, 3)})
                self.defs[name] = {"parameters": [f"p{i}" for i in range(len(types))], "rules": rules, "sites": self.sites}
                types = [r.choice("aan")] + types[1:]
            self.arity[name] = types
        nest = self.number(5)
        for i in range(3): self.pool[f"nest{i}"] = ["case", "option", 2, 1, nest]; nest = f"nest{i}"
        self.pool["pair"] = ["tuple", [self.number(6), self.number(9)]]
        last = list(self.arity)[-1]
        def root(env):
            first = self.put("call", last, [self.put("local", env[0][0])] + [self.any(env, 2) for _ in self.arity[last][1:]])
            c, name = r.random(), self.new()
            if c < .4: return self.put("tuple", [first, self.any(env, 2)])
            if c < .7: self.sites[name] = ["let", first, self.any(env + [(f"main.{name}", "a")], 3)]; return name
            return first
        self.plain("main", ["n"], root)
        del self.defs["main"]["parameters"][1:]
        x = r.choices([r.randint(0, 9), r.randint(20, 60), r.randint(200, 400), r.getrandbits(50)], [6, 3, 1, 1])[0]
        x = r.choices([self.number(x), "nest2", "pair"], [6, 2, 1])[0]
        doc = start(self.defs, 0, declarations=[["mark", 3]])
        doc["pool"], doc["admissions"] = self.pool, {"h": x}
        return doc


def with_grant(doc, W, C, L, schedule="no-external-interruption"):
    return {**doc, "grant": {"W": W, "C": C, "L": L}, "context": {**doc["context"], "schedule": schedule}}


def main(evaluator, first, count, stop_after=None, quiet=False):
    tally, ends, kinds, bad = collections.Counter(), collections.Counter(), collections.Counter(), []
    def one(seed, doc, observer="ordinary"):
        run = Run(doc).run()
        code, rows, said = record(evaluator, doc, observer)
        if code or not rows or rows[-1]["kind"] == "pre-entry": d = f"exit {code}: {said[:200]} {rows[-1:]}"
        else: d = differs(doc, rows, run)
        tally["runs"] += 1
        tally["checks"] += sum(1 for e in run.events if e["check"])
        s = run.end.get("stop", {})
        ends[s.get("axis") or ("planned " + run.stop[1] if s else [k for k in run.end if k != "blocks"][0])] += 1
        if d: bad.append((seed, d))
        if d and not quiet: print("DIFFERENT", seed, doc["grant"], doc["context"]["schedule"], d[:400], flush=True)
        return run
    for seed in range(first, first + count):
        if stop_after and len(bad) >= stop_after: break
        r = random.Random(seed)
        doc = Draw(seed).program()
        big, W = 10 ** 6, 12000 if r.random() < .15 else 1500
        a = one(seed, with_grant(doc, W, big, big))
        kinds.update(e["event"] for e in a.events)
        P = a.largest
        tally["loops of 100 events or more"] += len(a.events) >= 100
        def same(b, a, less):
            """A-f.1: just enough changes nothing; one short ends at the first check that asked for that much."""
            if b.end != a.end or b.largest != a.largest: bad.append((seed, "A-f.1"))
            first = next(k for k, e in enumerate(a.events) if e["check"] and e["values"] + e["calls"] + e["growth"] == a.largest)
            if less.end != {"stop": {"axis": "live"}} or len(less.events) != first + 1: bad.append((seed, "A-f.1, one short"))
        same(one(seed, with_grant(doc, W, big, P)), a, one(seed, with_grant(doc, W, big, P - 1)))
        w, c = a.paid
        if "stop" not in a.end:                         # exactly enough of all three
            if one(seed, with_grant(doc, w, c, P)).end != a.end: bad.append((seed, "exactly enough"))
        one(seed, with_grant(doc, r.randint(0, w), big, P))
        paid = [e for e in a.events if e["paid"] and e["check"] and e["event"] not in ("entry", "call")]
        if paid:                                        # exactly enough at one operation, then the end of work or of construction
            e = r.choice([e for e in paid if e["event"] == "divmod"] or paid)
            one(seed, with_grant(doc, e["sum"][0], e["sum"][1], P))
            one(seed, with_grant(doc, W, e["sum"][1] - 1, P))
        one(seed, with_grant(doc, W, r.randint(0, c), r.randint(P // 2, P)))
        if seed % 5 == 0: one(seed, with_grant(doc, W, big, P), "linked-exact")
        chosen = r.randrange(3)
        for k, after in enumerate(("before-quote", "hold", "commit")):
            e = r.choice(a.events)
            d, s = e["site"].split(".")
            stop = {"selection": [d, s, e["visit"]], "after": after, "cause": "drawn"}
            b = one(seed, with_grant(doc, W, big, big, stop))
            if k == chosen and b.largest:
                same(one(seed, with_grant(doc, W, big, b.largest, stop)), b, one(seed, with_grant(doc, W, big, b.largest - 1, stop)))
    if not quiet:
        print(f"programs {first} to {first + count - 1}: {len(bad)} differences", dict(tally))
        print("  ends", dict(ends.most_common())); print("  events of the first runs", dict(kinds.most_common()))
    return bad, tally


if __name__ == "__main__":
    bad, _ = main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), *map(int, sys.argv[4:5]))
    sys.exit(bool(bad))
