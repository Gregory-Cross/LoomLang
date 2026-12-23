W64 = 2**63            # a number of 64 digits; all sums below keep 64 digits
nil = ("case", "option", 0, ("tup", []))
def cons(h, t): return ("case", "option", 1, ("tup", [h, t]))
def wide(k): return ("tup", ["n"] * k)
def zero(n, z, nz): return ("of", ("cmp", n, 0), "order", [(1, "z", z)], nz)
build = (["n", "acc"], zero("n", "acc", ("call", "build", [("sub", "n", 1), cons("n", "acc")])))
map1 = (["l"], ("of", "l", "option", [(0, "u", "l"), (1, "q", cons(("add", ("get", "q", 0), 1), ("call", "map", [("get", "q", 1)])))], None))
revm = (["l", "acc"], ("of", "l", "option", [(0, "u", "acc"), (1, "q", ("call", "revm", [("get", "q", 1), cons(("add", ("get", "q", 0), 1), "acc")]))], None))
P = {}
# choice (a)
P["a1 named: let a=x+1 in (a+1)+1"] = ({"main": (["x"], ("let", "a", ("add", "x", 1), ("add", ("add", "a", 1), 1)))}, W64)
P["a1' unnamed: ((x+1)+1)+1"] = ({"main": (["x"], ("add", ("add", ("add", "x", 1), 1), 1))}, W64)
def chain(k):
    b = "a%d" % k
    for i in range(k, 0, -1): b = ("let", "a%d" % i, ("add", "a%d" % (i - 1) if i > 1 else "x", 1), b)
    return {"main": (["x"], b)}
P["a2 chain of 4 lets"] = (chain(4), W64)
P["a2 chain of 16 lets"] = (chain(16), W64)
P["a3 value moved: let a=x+1 in let b=a in b+1"] = ({"main": (["x"], ("let", "a", ("add", "x", 1), ("let", "b", "a", ("add", "b", 1))))}, W64)
P["a4 let l=build(20) in revm(l,nil)"] = ({"main": (["n"], ("let", "l", ("call", "build", ["n", nil]), ("call", "revm", ["l", nil]))), "build": build, "revm": revm}, 20)
P["a4' revm(build(20),nil)"] = ({"main": (["n"], ("call", "revm", [("call", "build", ["n", nil]), nil])), "build": build, "revm": revm}, 20)
P["a5 map(build(20))"] = ({"main": (["n"], ("call", "map", [("call", "build", ["n", nil])])), "build": build, "map": map1}, 20)
P["a5' revm twice"] = ({"main": (["n"], ("call", "rev", [("call", "revm", [("call", "build", ["n", nil]), nil]), nil])), "build": build, "revm": revm,
    "rev": (["l", "acc"], ("of", "l", "option", [(0, "u", "acc"), (1, "q", ("call", "rev", [("get", "q", 1), cons(("get", "q", 0), "acc")]))], None))}, 20)
P["a6 payload kept: of (some(x+1)) t -> let k=t+1 in k+1"] = ({"main": (["x"], ("of", ("case", "option", 1, ("add", "x", 1)), "option", [(0, "u", 0), (1, "t", ("add", ("add", "t", 1), 1))], None))}, W64)
dead = lambda body: {"main": (["n"], ("call", "f", ["n"])), "f": (["n"], zero("n", 0, body)), "g": (["n"], ("len", wide(20)))}
P["a7 dead tuple in a waiting call, n=100"] = (dead(("let", "t", wide(20), ("add", ("len", "t"), ("call", "f", [("sub", "n", 1)])))), 100)
P["a7' same, tuple in helper g"] = (dead(("add", ("call", "g", ["n"]), ("call", "f", [("sub", "n", 1)]))), 100)
P["a7'' same, not named"] = (dead(("add", ("len", wide(20)), ("call", "f", [("sub", "n", 1)]))), 100)
# choice (b)
P["b1 branch not taken: of x 1->x | else 20 fields"] = ({"main": (["x"], ("of", "x", "truth", [(1, "z", "x")], ("tup", ["x"] * 20)))}, ("case", "truth", 1, ("tup", [])))
P["b1' that branch in a helper"] = ({"main": (["x"], ("of", "x", "truth", [(1, "z", "x")], ("call", "h", ["x"]))), "h": (["x"], ("tup", ["x"] * 20))}, ("case", "truth", 1, ("tup", [])))
P["b2 last-place call: main(x)=g(x), g(x)=x"] = ({"main": (["x"], ("call", "g", ["x"])), "g": (["x"], "x")}, 1)
eo = lambda a, b: zero("n", a, ("call", b, [("sub", "n", 1)]))
def EO(n): return ({"main": (["n"], ("call", "even", ["n"])), "even": (["n"], eo(1, "odd")), "odd": (["n"], eo(0, "even"))}, n)
P["b3 even/odd, n=10"] = EO(10)
P["b3 even/odd, n=100"] = EO(100)
P["b3' one definition with a flag, n=100"] = ({"main": (["n"], ("call", "p", ["n", 1, 0])), "p": (["n", "a", "b"], zero("n", "a", ("call", "p", [("sub", "n", 1), "b", "a"])))}, 100)
rec = lambda other: zero("n", 0, ("add", 1, ("call", "f", [("sub", "n", 1)])))
def rare(n, helper):
    big = ("call", "h", ["n"]) if helper else ("len", wide(50))
    d = {"main": (["n"], ("call", "f", ["n"])), "f": (["n"], ("of", ("cmp", "n", 1000), "order", [(1, "z", big)], zero("n", 0, ("add", 1, ("call", "f", [("sub", "n", 1)])))))}
    if helper: d["h"] = (["n"], ("len", wide(50)))
    return (d, n)
P["b4 rare branch of 50 places in a recursion, n=100"] = rare(100, False)
P["b4' rare branch in a helper, n=100"] = rare(100, True)
ps = ["p%d" % i for i in range(20)]
P["b5 20 parameters, recursion, n=50"] = ({"main": (["n"], ("call", "f", ["n"] + [0] * 20)), "f": (["n"] + ps, zero("n", 0, ("add", 1, ("call", "f", [("sub", "n", 1)] + ps))))}, 50)
# choice (c)
P["c1 (x+1)+1"] = ({"main": (["x"], ("add", ("add", "x", 1), 1))}, W64)
loop = {"main": (["x"], ("call", "s", [3, ("add", "x", 1)])), "s": (["n", "s"], zero("n", "s", ("call", "s", [("sub", "n", 1), ("add", "s", 1)])))}
P["c2 loop s:=s+1, three turns"] = (loop, W64)
P["c3 compare of a wide number: cmp(x+1,1)"] = ({"main": (["x"], ("cmp", ("add", "x", 1), 1))}, W64)
