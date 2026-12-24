"""Start documents for the measurements. python3 -B programs.py NAME [SIZE] prints one.
short: 5 sites, no call. loop: SIZE turns of a call in last place, 11 lines of record each. wide: one definition with a chain of SIZE let.
tuple: one tuple of SIZE entries, then the last entry read. tour: the loop reads the last entry of a tuple of 1,000 in each of SIZE turns.
far: 200 turns that read the last entry of a tuple of SIZE. names: a chain of SIZE let, each reading the one before it."""
import json, sys


def doc(name, sites, pool, more={}, parameters=("x",), root="r", given="n"):
    return dict(batch="measure", start=name, context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"),
                export="b", program="P0", schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions={"input": given}, offered=["input"],
                grant=dict(W=10**12, C=10**12), declarations=[], program=dict(entry="main", definitions=dict(main=dict(parameters=list(parameters), root=root, sites=sites), **more)),
                selection=["main", "entry", 1], builtin_pool=[])


def walk(last):
    """walk(i, s, t): s if i = 0, else walk(i - 1, s + LAST, t)"""
    return dict(parameters=["i", "s", "t"], root="look", sites={
        "look": ["case_of", "test", "order", [[1, "done"]], "again"], "test": ["prim", "compare", ["i1", "z"]], "i1": ["local", "walk.i"], "z": ["literal", "zero"],
        "done": ["local", "walk.s"], "again": ["call", "walk", ["less", "more", "t1"]], "less": ["prim", "sub", ["i2", "o"]], "i2": ["local", "walk.i"], "o": ["literal", "one"],
        "more": ["prim", "add", ["s1", "v"]], "s1": ["local", "walk.s"], "t1": ["local", "walk.t"], **last})


def program(name, n):
    pool = {"n": n, "one": 1, "zero": 0}
    start = {"r": ["call", "walk", ["a", "b", "c"]], "a": ["literal", "n"], "b": ["literal", "zero"], "c": ["local", "main.x"]}
    if name == "short":
        return doc(name, {"r": ["prim", "add", ["a", "b"]], "a": ["prim", "sub", ["c", "d"]], "b": ["literal", "one"], "c": ["local", "main.x"], "d": ["literal", "one"]}, pool)
    if name == "loop":
        return doc(name, start, pool, dict(walk=walk({"v": ["local", "walk.i"]})))
    if name == "wide":
        sites = {}
        for k in range(n):
            sites["l%d" % k] = ["let", "i%d" % k, "l%d" % (k + 1)]
            sites["i%d" % k] = ["literal", "one"] if k % 7 else ["local", "main.x"]
        sites["l%d" % n] = ["local", "main.l%d" % (n // 2)]
        return doc(name, sites, pool, root="l0")
    if name == "tuple":
        return doc(name, {"r": ["get", "t", "k"], "k": ["literal", "last"], "t": ["tuple", ["e%d" % k for k in range(n)]], **{"e%d" % k: ["literal", "one"] for k in range(n)}}, {**pool, "last": n - 1})
    if name == "tour":
        return doc(name, start, {**pool, "last": 999, "row": ["tuple", ["one"] * 999 + ["zero"]]}, dict(walk=walk({"v": ["get", "t2", "k"], "t2": ["local", "walk.t"], "k": ["literal", "last"]})), given="row")
    if name == "far":
        return dict(program("tour", 200), start=name, pool={"n": 200, "last": n - 1, "one": 1, "zero": 0, "row": ["tuple", ["one"] * (n - 1) + ["zero"]]})
    if name == "names":
        sites = {"l%d" % k: ["let", "i%d" % k, "l%d" % (k + 1)] for k in range(n)}
        sites.update({"i%d" % k: ["local", "main.l%d" % (k - 1) if k else "main.x"] for k in range(n)})
        return doc(name, {**sites, "l%d" % n: ["local", "main.x"]}, pool, root="l0")
    raise SystemExit(__doc__)


if __name__ == "__main__":
    print(json.dumps(program(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)))
