"""B's question for edition 3: the same tests in the same order of ideas, choices instead of 0 and 1, the cut a list of sides, no helper calls.
usage: flow3.py B_PROGRAM EVALUATOR OUT"""
import copy, json, random, sys
from loomkit import Case, program, start, run
g = lambda x, i: ("get", x, i); call = lambda *a: ("call", *a)
YES, NO = ("lit", Case("truth", 1, ())), ("lit", Case("truth", 0, ()))
when = lambda a, b, arms, other=None: ("of", ("compare", a, b), "order", arms, other if other is not None else NO)
eq = lambda a, b, y: when(a, b, {1: y}); lt = lambda a, b, y: when(a, b, {0: y}); le = lambda a, b, y: when(a, b, {0: y, 1: y})
e = "e"
FLOW3 = program({
 # one chain of edges; sums for the point i on the way. An edge <from, to, capacity, flow>.
 "main": (["x"], eq(("len", "x"), 6, ("let", "n", g("x", 0), ("let", "s", g("x", 1), ("let", "t", g("x", 2), ("let", "c", g("x", 4), ("let", "v", g("x", 5),
          lt("s", "n", lt("t", "n", eq(("len", "c"), "n", eq(g("c", "s"), 1, eq(g("c", "t"), 0, call("edges", g("x", 3), ("len", g("x", 3)), "n", "c", 0, "v", "s", "t"))))))))))))),
 # every edge right, and the capacities that leave the cut
 "edges": (["E", "k", "n", "c", "a", "v", "s", "t"], when("k", 0, {1: eq("a", "v", call("points", "E", "n", "s", "t", "v"))},
          ("let", "j", ("sub", "k", 1), ("let", "e", g("E", "j"), eq(("len", e), 4, lt(g(e, 0), "n", lt(g(e, 1), "n", le(g(e, 3), g(e, 2),
           call("edges", "E", "j", "n", "c", when(g("c", g(e, 0)), 1, {1: when(g("c", g(e, 1)), 0, {1: ("add", "a", g(e, 2))}, "a")}, "a"), "v", "s", "t"))))))))),
 "points": (["E", "k", "s", "t", "v"], when("k", 0, {1: YES}, ("let", "i", ("sub", "k", 1),
          eq(call("sum", "E", ("len", "E"), "i", 0, when("i", "t", {1: "v"}, 0)), call("sum", "E", ("len", "E"), "i", 1, when("i", "s", {1: "v"}, 0)), call("points", "E", "i", "s", "t", "v"))))),
 "sum": (["E", "k", "i", "p", "a"], when("k", 0, {1: "a"}, ("let", "j", ("sub", "k", 1), ("let", "e", g("E", "j"),
          call("sum", "E", "j", "i", "p", when(g(e, "p"), "i", {1: ("add", "a", g(e, 3))}, "a")))))),
}, {})
def good(n, s, t, E, c, v):
    side = lambda i: c >> i & 1
    return s < n and t < n and c < 1 << n and side(s) == 1 and side(t) == 0 and all(u < n and w < n and f <= k for u, w, k, f in E) and \
        all(sum(f for u, w, k, f in E if u == i) + v * (i == t) == sum(f for u, w, k, f in E if w == i) + v * (i == s) for i in range(n)) and sum(k for u, w, k, f in E if side(u) and not side(w)) == v
if __name__ == "__main__":
    B = json.load(open(sys.argv[1])); ev = sys.argv[2]
    bits = lambda n, c: tuple(c >> i & 1 for i in range(n))
    net = (4, 0, 3, ((0,1,3,3),(0,2,2,2),(1,2,1,1),(1,3,2,2),(2,3,3,3)), 1, 5)
    cyc = (4, 0, 3, ((0,1,5,5),(1,0,2,2),(1,2,3,3),(2,3,4,4),(3,2,1,1),(1,1,7,7)), 3, 3)
    chain = lambda n: (n, 0, n - 1, tuple((i, i + 1, 9, 9) for i in range(n - 1)), 1, 9)
    k = lambda m: (2*m+2, 2*m, 2*m+1, tuple([(2*m,i,1,1) for i in range(m)]+[(i,m+j,1,int(i==j)) for i in range(m) for j in range(m)]+[(m+j,2*m+1,1,1) for j in range(m)]), 1<<2*m, m)
    for title, q in (("the page's network", net), ("flow in a circle and a loop", cyc), ("wrong flow", (4,0,3,((0,1,3,4),)+net[3][1:],1,5)), ("a line of 16", chain(16)), ("all pairs 4 by 4", k(4))):
        r = [run(ev, start(copy.deepcopy(B), q, "a4-pair"), 100), run(ev, start(copy.deepcopy(FLOW3), q[:4] + (bits(q[0], q[4]), q[5]), "a3b-pair"), 100)]
        row = {"case": title, "should": good(*q), "B": r[0], "edition3": r[1]}; open(sys.argv[3], "a").write(json.dumps(row, ensure_ascii=False) + "\n")
        print(title, good(*q), *[(x["answer"], x.get("work"), x.get("construction"), x.get("lines"), x.get("bytes"), x.get("seconds")) for x in r], flush=True)
    rnd = random.Random(601); wrong = yes = 0
    for _ in range(120):
        n = rnd.randint(2, 4); s, t = rnd.sample(range(n), 2)
        E = tuple((rnd.randrange(n), rnd.randrange(n), (c := rnd.randint(0, 2)), rnd.randint(0, c)) for _ in range(rnd.randint(1, 4)))
        v = sum(f for u, w, _, f in E if u == s) - sum(f for u, w, _, f in E if w == s); v = max(v, 0); c = rnd.randrange(1 << n) | 1 << s
        q = (n, s, t, E, c & ~(1 << t), v); y = good(*q); yes += y
        a = run(ev, start(copy.deepcopy(B), q, "a4-pair"))["answer"]; b = run(ev, start(copy.deepcopy(FLOW3), q[:4] + (bits(n, q[4]), v), "a3b-pair"))["answer"]
        wrong += (a == 1) != y; wrong += (b == "truth.1(⟨⟩)") != y
    print("random questions: 120, yes:", yes, "wrong answers of either program:", wrong)
