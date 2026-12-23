"""Programs of our own, edition 3 (profile a3b-pair) and a few of E2 and E1: every form, many lengths, deep and wide values, long loops.

programs() gives small ones, for the sweep of refusals at every step. large() gives the big ones, each with a name, for one run in each build.
`python own.py CONFIG [--mode M]` runs the large ones and `python own.py CONFIG --random N --seed S` N random programs of plan_runs.py's writer.
"""
import argparse, collections, json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import lab
import a1_emit

lab.sys.path.insert(0, str(lab.M2 / "development"))
sys.set_int_max_str_digits(0)
BASE = dict(e=["tuple", []], none=["case", "option", 2, 0, "e"])


def fn(root, sites, *parameters):
    return dict(parameters=list(parameters or ("p",)), root=root, sites=sites)


def doc(name, d, pool, offer, declare=(("a", 2),), builtin=("e", "none"), profile="a3b-pair", grant=None, **more):
    return name, a1_emit.written(dict(
        batch="OWN", start=name, context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile),
        export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict(BASE, **pool), admissions=dict(h=offer), offered=["h"], grant=grant or dict(W=10**15, C=10**15), declarations=[list(x) for x in declare],
        program=dict(entry="d", definitions=dict(d=d, **more)), selection=["d", next(iter(d["sites"])), 1], builtin_pool=list(builtin)))


class Tree:
    """Sites from nested lists: ["prim","add",[x,y]] with children in place of names."""
    def __init__(self, x):
        self.sites, self.n = {}, 0
        self.root = self.put(x)

    def put(self, x):
        name = f"n{self.n}"; self.n += 1
        self.sites[name] = None
        kind, rest = x[0], x[1:]
        if kind in ("local", "literal"):
            y = list(x)
            if kind == "local" and callable(x[1]):
                y = ["local", x[1](self)]
        elif kind in ("prim", "call"):
            y = [kind, rest[0], [self.put(c) for c in rest[1]]]
        elif kind == "tuple":
            y = [kind, [self.put(c) for c in rest[0]]]
        elif kind == "case":
            y = [kind, rest[0], rest[1], self.put(rest[2])]
        elif kind == "case_of":
            y = [kind, self.put(rest[0]), rest[1], [[k, self.put(b(name) if callable(b) else b)] for k, b in rest[2]], None if rest[3] is None else self.put(rest[3])]
        elif kind == "let":  # ["let", value, body(name)]
            y = [kind, self.put(rest[0]), self.put(rest[1](name))]
        else:  # get, length
            y = [kind, *[self.put(c) for c in rest]]
        self.sites[name] = y
        return name


def tree(x, *parameters):
    t = Tree(x)
    return fn(t.root, t.sites, *parameters)


L = lambda x: ["literal", x]
V = lambda x: ["local", x]
add = lambda x, y: ["prim", "add", [x, y]]
sub = lambda x, y: ["prim", "sub", [x, y]]
cmp = lambda x, y: ["prim", "compare", [x, y]]


def every_form():
    body = ["let", add(V("d.p"), L("k")), lambda a: ["let", ["tuple", [V("d." + a), V("d." + a), L("k"), ["case", "a", 1, V("d.p")]]], lambda t:
            ["case_of", cmp(V("d." + a), L("big")), "order",
             [(0, lambda q: ["tuple", [["get", V("d." + t), L("one")], ["length", V("d." + t)], V(f"d.{q}.b0"), sub(L("big"), V("d." + a)), ["call", "f", [V("d." + t), V("d.p")]]]]),
              (1, V("d." + t))], L("k")]]]
    f = tree(["let", ["get", V("f.t"), V("f.i")], lambda x: ["case_of", V("f." + x), "option", [(0, lambda q: V(f"f.{q}.b0")), (1, L("k"))], None]], "t", "i")
    return tree(body), f


def loop(body_last, sites=()):
    """f(n,x): if n = 0 give x, else jump to f(n-1, step(x))"""
    return tree(["case_of", cmp(V("f.n"), L("zero")), "order", [(1, V("f.x"))], ["call", "f", [sub(V("f.n"), L("one")), body_last]]], "n", "x")


NUMBERS = dict(zero=0, one=1)
WIDTHS = [1, 2, 31, 32, 33, 63, 64, 65, 95, 96, 97, 128, 129, 300]


def programs():
    d, f = every_form()
    pool = dict(k=5, big=2**64 + 3, one=1)
    for name, p in (("small", 0), ("equal", 2**64 - 2), ("greater", 2**70)):
        yield doc("every-form-" + name, d, dict(pool, x=p), "x", f=f)
    yield doc("every-form-tuple", d, dict(pool, x=["tuple", ["k", "one"]]), "x", f=f)
    for w in (1, 31, 32, 33, 64, 65):
        a, b = 2**w - 1, 2**(w - 1)
        pool = dict(a=a, one=1) if b in (a, 1) else dict(a=a, b=b, one=1)
        y = "b" if "b" in pool else "one"
        if a == 1: pool = dict(one=1); y = "one"
        x = "a" if "a" in pool else "one"
        yield doc(f"numbers-{w}", tree(["tuple", [add(V("d.p"), L("one")), sub(V("d.p"), L(y)), sub(L("one"), V("d.p")), cmp(V("d.p"), L(y)), cmp(V("d.p"), V("d.p")), add(V("d.p"), V("d.p"))]]), pool, x)
    go = tree(["call", "f", [V("d.p"), L("one")]])
    for n in (0, 1, 3):
        yield doc(f"loop-double-{n}", go, dict(NUMBERS, **({f"n": n} if n > 1 else {})), {0: "zero", 1: "one"}.get(n, "n"), f=loop(add(V("f.x"), V("f.x"))))
        yield doc(f"loop-nest-{n}", go, dict(NUMBERS, **({f"n": n} if n > 1 else {})), {0: "zero", 1: "one"}.get(n, "n"), f=loop(["tuple", [V("f.x"), ["case", "a", 0, V("f.x")]]]))
    # none by itself, as an argument, twice, through a jump
    yield doc("bare-none", tree(["call", "g", [["case_of", V("d.p"), "a", [(0, lambda q: V(f"d.{q}.b0"))], V("d.p")], ["case_of", V("d.p"), "a", [(1, L("one"))], L("zero")]]]),
              NUMBERS, "one", g=tree(["tuple", [V("g.x"), V("g.y")]], "x", "y"))
    # an analysis inside an analysis' subject, inside an argument, with a payload that only the subject holds
    yield doc("payload-last-holder", tree(["case_of", ["case", "a", 1, ["tuple", [add(V("d.p"), V("d.p"))]]], "a", [(1, lambda q: ["get", V(f"d.{q}.b0"), L("zero")])], L("zero")]), NUMBERS, "one")
    yield doc("subject-in-subject", tree(["case_of", ["case_of", ["case", "a", 0, ["case", "a", 1, V("d.p")]], "a", [(0, lambda q: V(f"d.{q}.b0")), (1, lambda q: L("one"))], None], "a",
              [(0, L("zero")), (1, lambda q: ["tuple", [V(f"d.{q}.b1"), V(f"d.{q}.b1")]])], None]), NUMBERS, "one")
    # wrong kinds and indices
    T = dict(NUMBERS, t=["tuple", ["zero", "one"]], two=2, wide=2**64, c=["case", "a", 2, 1, "one"])
    for i in ("zero", "one", "two", "wide", "t", "c"):
        yield doc("get-" + i, tree(["tuple", [["get", V("d.p"), L(i)], ["get", L(i), V("d.p")], ["length", L(i)], add(V("d.p"), L(i)), cmp(L(i), V("d.p"))]]), T, "t")
    # frames without a jump, up to 5
    yield doc("frames", go, dict(NUMBERS, n=5), "n", f=tree(["case_of", cmp(V("f.n"), L("zero")), "order", [(1, V("f.x"))], ["tuple", [["call", "f", [sub(V("f.n"), L("one")), V("f.x")]], V("f.n")]]], "n", "x"))


def large():
    go = tree(["call", "f", [V("d.p"), L("one")]])
    N = lambda n: dict(NUMBERS, n=n)
    yield doc("loop 1500, doubling", go, N(1500), "n", f=loop(add(V("f.x"), V("f.x"))))
    yield doc("loop 3000, constant", go, N(3000), "n", f=loop(V("f.x")))
    yield doc("loop 4000, a value 4000 deep, given back by the tuple's end", tree(["length", ["tuple", [["call", "f", [V("d.p"), L("one")]]]]]), N(4000), "n", f=loop(["tuple", [V("f.x")]]))
    yield doc("loop 3000, deep cases, printed", go, N(3000), "n", f=loop(["case", "a", 1, V("f.x")]))
    yield doc("loop 200, both slots shared, printed: over a limit", go, N(200), "n", f=loop(["tuple", [V("f.x"), V("f.x")]]))
    yield doc("loop 200, both slots shared, only released", tree(["length", ["tuple", [["call", "f", [V("d.p"), L("one")]]]]]), N(200), "n", f=loop(["tuple", [V("f.x"), V("f.x")]]))
    yield doc("frames beyond 64", go, N(100), "n", f=tree(["case_of", cmp(V("f.n"), L("zero")), "order", [(1, V("f.x"))], ["tuple", [["call", "f", [sub(V("f.n"), L("one")), V("f.x")]], V("f.n")]]], "n", "x"))
    yield doc("frames beyond 64 in subjects", go, N(100), "n", f=tree(["case_of", ["call", "f", [V("f.n"), V("f.x")]], "option", [], V("f.x")], "n", "x"))
    same = tree(["tuple", [add(V("d.p"), L("y")), sub(V("d.p"), L("y")), sub(L("y"), V("d.p")), cmp(V("d.p"), L("y")), cmp(L("y"), V("d.p"))]])
    r = random.Random(5)
    for w in (1000, 4096, 4097, 9999, 15000, 19000, 20500, 22000, 24000, 40000):
        x = r.getrandbits(w) | 1 << (w - 1)
        yield doc(f"numbers of {w} digits", same, dict(NUMBERS, x=x, y=x ^ 1), "x")
        yield doc(f"compare of {w} digits", tree(cmp(V("d.p"), L("y"))), dict(NUMBERS, x=x, y=x ^ 1), "x")
        yield doc(f"carry through {w} digits", tree(["tuple", [add(V("d.p"), L("one")), sub(add(V("d.p"), L("one")), L("one"))]]), dict(NUMBERS, x=2**w - 1), "x")
    yield doc("a literal of 200,000 digits, printed", tree(V("d.p")), dict(NUMBERS, x=["natural", 200000, "1" * 200000]), "x")
    yield doc("a literal of 60,000 decimal digits", tree(cmp(V("d.p"), L("one"))), dict(NUMBERS, x=10**59999 + 7), "x")
    yield doc("a chain of 60,000 tuples in the pool", tree(["length", V("d.p")]), {**NUMBERS, "t0": ["tuple", ["one"]], **{f"t{i}": ["tuple", [f"t{i-1}"]] for i in range(1, 60000)}}, "t59999")
    yield doc("the same chain, printed", tree(V("d.p")), {**NUMBERS, "t0": ["tuple", ["one"]], **{f"t{i}": ["tuple", [f"t{i-1}"]] for i in range(1, 9000)}}, "t8999")
    yield doc("a tuple of 90,000 fields", tree(["get", V("d.p"), L("i")]), dict(NUMBERS, i=89999, t=["tuple", ["one"] * 90000]), "t")
    yield doc("a formed tuple of 300 fields", tree(["length", ["tuple", [add(V("d.p"), L("one"))] * 300]]), NUMBERS, "zero")
    many = [f"p{i}" for i in range(300)]
    yield doc("a call with 300 arguments", tree(["call", "g", [V("d.p")] * 300]), NUMBERS, "one", g=tree(["tuple", [V("g." + x) for x in many]], *many))
    deep = V("d.p")
    for _ in range(300): deep = add(deep, L("one"))
    try:
        sys.setrecursionlimit(20000)
        yield doc("a sum of 300 terms, left", tree(deep), NUMBERS, "one")
    except RecursionError:
        pass
    yield doc("a case number beyond a word", tree(V("d.p")), dict(NUMBERS, x=["case", "h", 10**40, 10**30, "one"]), "x", declare=[["h", 10**40]])
    yield doc("the last case number in a word", tree(["case_of", V("d.p"), "h", [(2**64 - 2, L("one"))], L("zero")]), dict(NUMBERS, x=["case", "h", 10**40, 2**64 - 2, "one"]), "x", declare=[["h", 10**40]])
    yield doc("a case number equal to SIZE_MAX", tree(V("d.p")), dict(NUMBERS, x=["case", "h", 10**40, 2**64 - 1, "one"]), "x", declare=[["h", 10**40]])
    for g in (dict(W=2**64 - 1, C=2**64 - 1), dict(W=2**64, C=2**64), dict(W=10**4000, C=10**4000), {}, dict(W=5)):
        yield doc(f"grant {str(g)[:30]}", tree(add(V("d.p"), V("d.p"))), NUMBERS, "one", grant=g or dict())


def random_programs(count, seed):
    import plan_runs
    rng = random.Random(seed)
    names = [p for p in plan_runs.FORMS]
    for k in range(count):
        profile = names[k % len(names)] if k % 3 else "a3b-pair"
        data = plan_runs.document(profile, *plan_runs.written(rng, profile, False))
        data["context"]["descriptors"].update(canonical="K0", hash="H0")  # an image asks for these two
        data["grant"] = dict(W=3000, C=3000)  # some of these programs never end
        yield f"random {seed}/{k} {profile}", a1_emit.written(data)


def random_run(x, config, mode, runs=8):
    """The program on its grant, then cut at random grants and with random allocations and writes refused. Gives (name, tags, faults)."""
    name, raw = x
    rng, tags, faults = random.Random(name), [], []
    try:
        image, _ = lab.build(raw, config, mode)
    except ValueError as e:
        return name, ["refused by the emitter: " + str(e)[:40]], []
    for k in range(runs):
        grant = dict(W=3000, C=3000) if k in (0, 5, 6, 7) else dict(W=rng.randint(0, 60), C=rng.choice([0, 1, rng.randint(0, 40), 3000]))
        env = {5: dict(LOOM_FAIL_ALLOC=rng.randint(1, 250)), 6: dict(LOOM_FAIL_ALLOC=rng.randint(1, 250), LOOM_FAIL_ALLOC_ON=1), 7: dict(LOOM_FAIL_WRITE=rng.randint(1, 12))}.get(k, {})
        got = lab.run(image, lab.offer_of(raw, rng.choice(["ordinary", "linked-exact"]), False, grant), **env)
        end = "refused start" if got[0] == 2 else "pre-entry report" if b'"kind":"pre-entry"' in got[1] else "cut" if b'"stop":{"axis"' in got[1] else "whole"
        tags.append(("plain" if not env else "host refusal") + f", exit {got[0]}, {end if got[0] in (0, 2) else 'stopped'}")
        if v := lab.verdict(got):
            faults.append((k, grant, env, v))
    return name, tags, faults


def main():
    a = argparse.ArgumentParser(); a.add_argument("config"); a.add_argument("--mode", default="production"); a.add_argument("--random", type=int, default=0)
    a.add_argument("--seed", type=int, default=1); a.add_argument("--jobs", type=int, default=2); a.add_argument("--timeout", type=int, default=100)
    a.add_argument("--only", default=""); a.add_argument("--quiet", action="store_true")
    a = a.parse_args(); t0 = time.time()

    def one(x):
        name, raw = x
        t = time.time()
        try:
            image, _ = lab.build(raw, a.config, a.mode)
            offer = lab.offer_of(raw, "linked-exact", True)
        except ValueError as e:
            return name, "refused by the emitter: " + str(e)[:60], 0, 0, b"", None
        got = lab.run(image, offer, timeout=a.timeout)
        return name, f"exit {got[0]}", len(got[1]), time.time() - t, got[2][:110], lab.verdict(got)
    kinds, bad = collections.Counter(), 0
    if a.random:
        with ThreadPoolExecutor(a.jobs) as pool:
            for name, tags, faults in pool.map(lambda x: random_run(x, a.config, a.mode), random_programs(a.random, a.seed)):
                kinds.update(tags); bad += len(faults)
                for f in faults: print("FAULT", name, *f)
        print(a.config, a.mode, f"random, seed {a.seed}", dict(sorted(kinds.items())), bad, "faults", f"{time.time()-t0:.0f} s")
        sys.exit(bool(bad))
    source = (x for x in large() if a.only in x[0])
    with ThreadPoolExecutor(a.jobs) as pool:
        for name, end, size, seconds, err, v in pool.map(one, source):
            kinds[end] += 1; bad += bool(v)
            if v or not a.quiet:
                print(f"{name}: {end}, {size} bytes, {seconds:.1f} s", err or "", "FAULT " + v if v else "")
    print(a.config, a.mode, "large", dict(kinds), bad, "faults", f"{time.time()-t0:.0f} s")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
