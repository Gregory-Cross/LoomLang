"""Is what the checker accepts right?  python accepted.py DELIVERIES COUNT [FIRST]
Draws documents of the checker's own language (one definition, no call) with other grants, stops and visits than the contributor's, gives the writer's
text to the checker, and runs each accepted text with both observers."""
import collections, json, random, sys
from pathlib import Path
import lab
sys.path.insert(0, str(Path(sys.argv[1]) / "0449"))
import checker


def make(seed):
    r = random.Random(seed)
    values = [0, 1, 2, 3, 7, 2**31, 2**32 - 1, 2**32, 2**64, 2**64 - 1, r.getrandbits(130)]
    pool = {f"v{i}": v for i, v in enumerate(r.sample(values, r.randint(1, 7)))}
    sites, left = {}, [r.choice([1, 4, 12, 40])]

    def go(depth):
        n = f"n{len(sites)}"; sites[n] = None; left[0] -= 1
        kind = "leaf" if depth == 0 or left[0] <= 0 else r.choice(["add", "sub", "tuple", "tuple", "get", "length", "leaf"])
        if kind == "leaf":
            sites[n] = r.choice([["local", "d.p"], ["literal", r.choice(list(pool))]])
        elif kind == "tuple":
            sites[n] = ["tuple", [go(depth - 1) for _ in range(r.randint(0, 4))]]
        elif kind == "length":
            sites[n] = ["length", go(depth - 1)]
        elif kind == "get":
            sites[n] = ["get", go(depth - 1), go(depth - 1)]
        else:
            sites[n] = ["prim", kind, [go(depth - 1), go(depth - 1)]]
        return n
    root = go(r.randint(0, 6))
    order = list(sites); r.shuffle(order)
    events = ["entry", *sites]
    stop = "no-external-interruption"
    if r.random() < .5:
        stop = dict(selection=["d", r.choice(events), r.choice([1, 1, 1, 2])], after=r.choice(["before-quote", "hold", "commit"]), cause=r.choice(["timer", "guard"]))
    top = r.choice([3, 20, 150, 10**6, 2**64 + 5])
    handles = {f"h{i}": r.choice(list(pool)) for i in range(r.randint(1, 3))}
    return dict(batch="A", start=f"S{seed}", pool=pool, builtin_pool=[], admissions=handles, offered=[r.choice([*handles, *handles, "none"])],
                grant=dict(W=r.randint(0, top), C=r.randint(0, top)), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites={n: sites[n] for n in order}))),
                selection=["d", r.choice(events), r.choice([1, 1, 1, 2, 0])],
                context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3a-pair"), export="b", program="P", schedule=stop, scope="serial-root"))


def one(seed):
    data = lab.raw(make(seed))
    try:
        c = lab.text(data)
    except ValueError as e:
        return seed, "writer refuses: " + str(e)[:40], None
    ok, why = checker.check(json.loads(data), c)
    if not ok:
        return seed, "checker refuses: " + why, None
    ref = lab.reference(data, "ordinary")
    last = b"" if not ref[1] else ref[1].splitlines()[-1]
    kind = "pre-entry report" if b'"kind":"pre-entry"' in last else "result" if b'"result":' in last else "stop: axis" if b'"axis"' in last else "stop: cause" if last else "refused"
    v = lab.judge(data, c)
    return seed, kind, " / ".join(v.get(o, "compiler refuses") for o in lab.OBSERVERS)


if __name__ == "__main__":
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    with lab.pool() as p:
        rows = list(p.map(one, range(first, first + int(sys.argv[2])), chunksize=8))
    for (kind, v), n in sorted(collections.Counter((r[1], r[2] or "") for r in rows).items()):
        print(f"{n:5} {kind:30} {v}")
    print("not equal:", [r for r in rows if r[2] not in (None, "equal / equal")][:10])
