"""Programs that each hoard one kind of thing. usage: probes.py FOLDER [a5-live]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "trial"))
from examples import start, v, lit
def loop(params, done, again): return (params, ("case_of", ("prim", "compare", v("f.n"), lit("zero")), "order", [(1, done)], again))
def less(): return ("prim", "sub", v("f.n"), lit("one"))
def made(n, profile="a4-pair"):
    P = {"zero": 0, "one": 1, "n": n}; k = dict(profile=profile, W=9 * 10**9, C=9 * 10**9, L=10**12); out = {}
    def put(name, defs): out[f"{name}-{n:04}"] = start(f"{name}-{n:04}", defs, P, "n", **k)
    two = {"main": (["x"], ("call", "f", v("main.x"), lit("zero")))}
    put("tuples", {**two, "f": loop(["n", "a"], v("f.a"), ("call", "f", less(), ("tuple", v("f.a"), v("f.n"))))})              # a list of numbers, kept
    put("cases", {**two, "f": loop(["n", "a"], v("f.a"), ("call", "f", less(), ("case", "option", 1, v("f.a"))))})                # cases in cases
    put("bignum", {"main": (["x"], ("call", "f", v("main.x"), lit("one"))), "f": loop(["n", "a"], v("f.a"), ("call", "f", less(), ("prim", "add", v("f.a"), v("f.a"))))})   # one number of n digits
    names = v("f.n")
    e = ("tuple", ("call", "f", less()), v("f.n"))
    for i in range(12): e = ("as", f"t{i}", ("let", v("f.n"), e))
    put("names", {"main": (["x"], ("call", "f", v("main.x"))), "f": loop(["n"], lit("zero"), e)})                                    # calls that wait with 13 names each
    put("calls", {"main": (["x"], ("call", "f", v("main.x"))), "f": loop(["n"], lit("zero"), ("prim", "add", ("call", "f", less()), lit("one")))})   # calls that wait with one name
    turn = lambda me, other: (["n", "a"], ("case_of", ("prim", "compare", v(me + ".n"), lit("zero")), "order", [(1, v(me + ".a"))], ("call", other, ("prim", "sub", v(me + ".n"), lit("one")), ("tuple", v(me + ".n")))))
    put("turns", {"main": (["x"], ("call", "f", v("main.x"), lit("zero"))), "f": turn("f", "g"), "g": turn("g", "f")})             # two definitions in turn, nothing kept
    return out
if __name__ == "__main__":
    f = pathlib.Path(sys.argv[1]); f.mkdir(exist_ok=True)
    for n in (25, 100, 400):
        for name, d in made(n, *sys.argv[2:]).items(): (f / (name + ".json")).write_text(json.dumps(d))
