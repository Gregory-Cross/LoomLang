"""edge.py : the edge of the tables of open sets and their places"""
from lab import *
OPTS = [("gcc", ""), ("clang", "-O2")]
def bounds(t): m = re.search(r"loom_a1_sets,loom_a1_positions,(\d+),(\d+),", t); return tuple(map(int, m.groups()))
def cut(ds, dp):
    def f(t):
        s, p = bounds(t); a, b = s - ds, p - dp
        for n, x, y in (("sets", s, a), ("positions", p, b)): assert t.count("loom_a1_%s[%d]" % (n, x)) == 1; t = t.replace("loom_a1_%s[%d]" % (n, x), "loom_a1_%s[%d]" % (n, max(y, 1)))
        return t.replace("loom_a1_sets,loom_a1_positions,%d,%d," % (s, p), "loom_a1_sets,loom_a1_positions,%d,%d," % (a, b))
    return f
leaf = dict(id=D("n", "r", r=L("id.n")), two=D("a b", "r", r=["tuple", ["x", "y"]], x=L("two.a"), y=L("two.b")))
EDGE = { # calls in the root alone, or in one frame of the longest chain alone
 "leaf": (dict(main=D("x", "r", r=["call", "id", ["a"]], a=L("main.x")), id=leaf["id"]), P01, 5),
 "leaf-3-deep": (dict(main=D("x", "r", r=["call", "id", ["s"]], s=["call", "id", ["t"]], t=["call", "id", ["a"]], a=L("main.x")), id=leaf["id"]), P01, 5),
 "leaf-second-place": (dict(main=D("x", "r", r=["call", "two", ["a", "s"]], a=L("main.x"), s=["call", "two", ["b", "c"]], b=K("one"), c=L("main.x")), two=leaf["two"]), P01, 5),
 "root-jumps": (dict(main=D("x", "k", k=["case_of", "c", "order", [[0, "d"]], "e"], c=["prim", "compare", ["c1", "c2"]], c1=L("main.x"), c2=K("one"), d=L("main.x"), e=["call", "main", ["m"]], m=["prim", "sub", ["m1", "m2"]], m1=L("main.x"), m2=K("one"))), P01, 5),
}
def main():
    print("tree", TREE)
    docs = [*((n, four(d)) for n, d in text_docs()), *((n, own(n)) for n in OWN), *((n, doc(*EDGE[n])) for n in EDGE)]
    print("program | depth | sets: number, most reached | places: number, most reached | one smaller: exit, last words (sets; places)")
    for n, d in docs:
        for depth in (1, 2, 3, 64):
            f = image(d, depth); s, p = bounds(bundle(d, depth)["program.c"].decode()); most = [0, 0]
            for v, e in inputs(n, d):
                z = run(f, e) if v == "own" else run(image(e, depth), e)
                if z.trial: most = [max(most[0], z.trial["sets"]), max(most[1], z.trial["positions"])]
            z = run(f, d); most = [max(most[0], z.trial["sets"]), max(most[1], z.trial["positions"])]; res = []
            if most == [s, p] or most[0] == s or most[1] == p:
                for a, b in ((1, 0), (0, 1)):
                    for cc, o in OPTS:
                        y = run(image(d, depth, cc, o, text=cut(a, b)), d); res.append("exit %d %s%s" % (y.exit, y.err, "" if y.bad else " no violation"))
            else: # far enough down it fails too
                for a, b in ((s - most[0], 0), (s - most[0] + 1, 0), (0, p - most[1]), (0, p - most[1] + 1)):
                    if s - a < 1 or p - b < 1: res.append("(0 left)"); continue
                    y = run(image(d, depth, text=cut(a, b)), d); res.append("less %d,%d: exit %d %s" % (a, b, y.exit, [x[11:] for x in y.err]))
            print(n, "|", depth, "| %d, %d%s | %d, %d%s |" % (s, most[0], " EXACT" if s == most[0] else "", p, most[1], " EXACT" if p == most[1] else ""), "; ".join(res), flush=True)
if __name__ == "__main__": main()
