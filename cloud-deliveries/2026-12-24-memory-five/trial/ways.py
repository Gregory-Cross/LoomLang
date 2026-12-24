"""The same answer written in two ways: how much is held? usage: ways.py EVALUATOR"""
import sys; from examples import *
ev = sys.argv[1]; P = {"zero": 0, "one": 1, "x": 100}
stop = lambda f, done, again: ("case_of", ("prim", "compare", v(f + ".n"), lit("zero")), "order", [(1, done)], again)
less = lambda f: ("prim", "sub", v(f + ".n"), lit("one"))
many = (["n", "a"], stop("many", v("many.a"), ("call", "many", less("many"), T(v("many.a"), v("many.n")))))       # a chain of 100 pairs
tail = (["n", "a"], stop("add", v("add.a"), ("call", "add", less("add"), ("prim", "add", v("add.a"), v("add.n")))))
wait = (["n"], stop("sum", lit("zero"), ("prim", "add", ("call", "sum", less("sum")), v("sum.n"))))
W = {
 "sum of 1 to 100, adding on the way back": {"main": (["x"], ("call", "sum", X)), "sum": wait},
 "the same, adding on the way in": {"main": (["x"], ("call", "add", X, lit("zero"))), "add": tail},
 "a chain is measured, named, then other work waits": {"main": (["x"], ("as", "t", ("let", ("call", "many", X, lit("zero")), T(("length", v("main.t")), ("call", "sum", X))))), "many": many, "sum": wait},
 "the same, the chain never named": {"main": (["x"], T(("length", ("call", "many", X, lit("zero"))), ("call", "sum", X))), "many": many, "sum": wait},
}
for n, defs in W.items():
    rows = [json.loads(l) for l in run(ev, start("w", defs, P, "x"))[1].splitlines()]
    print(f"{n:<52} {rows[-1]['largest_alive']:>6}   {json.dumps(rows[-1]['projection']['result'])}")
