"""Every example of PAGE.md, by alive.py and by the evaluator. python3 -B examples.py EVALUATOR
Each stands here with the checks (A+g) that the page prints; a wrong number on the page or in a build ends with exit 1."""
import sys
from against import differs, record
from alive import Run
from write import program

S = lambda v: ("#", "option", 1, v)
x1 = lambda e, **more: {"main": (("x",), e), **more}
T = lambda *e: ("t", *e)
case = lambda e: ("c", "option", 1, e)
g = (("y",), ("add", "y", 1))
i = (("y",), "y")
E = {   # name on the page: (program, input, checks)
    "entry": (x1("x"), 7, "1"),
    "operand": (x1(T(T("x"), T("x"))), 7, "1 1+2 3+2 5+3"),
    "subject": (x1(("of", case("x"), "option", {1: ("p", T("p"))}, 0)), 7, "1 1+2 1+2"),
    "parameter": (x1(("call", "k", T("x")), k=(("y",), T())), 7, "1 1+2 3+2 5+1"),
    "variable": (x1(("call", "k", "x"), k=[([("option", 1, "v")], ("call", "i", "v"))], i=i), S(7), "1 1+2 3+3"),
    "let": (x1(T(("let", "a", T("x"), 0), T("x"))), 7, "1 1+2 1+2 3+3"),
    "slot": (x1(("get", T(T("x"), "x"), 0)), 7, "1 1+2 3+3"),
    "no rule": (x1(("call", "k", T("x")), k=[([("option", 1, "v")], "v")]), 7, "1 1+2 3+2"),
    "twice": (x1(("let", "t", T("x", "x"), T("t", "t"))), 7, "1 1+3 4+3"),
    "nothing formed": (x1(T(("divmod", "x", 0), ("get", "x", 0))), 7, "1 1+3 4+3"),
    "written empty": (x1(T()), 7, "1 1+1"),
    "division": (x1(("get", ("divmod", "x", 2), 0)), 7, "1 1+6"),
    "comparison": (x1(("compare", "x", "x")), 7, "1 1+2"),
    "waits": (x1(T(("call", "g", "x"), ("call", "g", "x")), g=g), 3, "1 1+2 3+3 4+3 7+3 7+3"),
    "one site": (x1(("both", "add", ("call", "g", "x")), g=g), 3, "1 1+2 3+3 4+3 7+3 7+4"),
    "jump": (x1(("call", "go", "x", "x"), go=[([("option", 1, "v"), "w"], ("call", "go", "v", T("v"))), (["a", "z"], "z")]), S(S(7)), "1 1+2 3+2 5+2"),
    "running": (x1(("let", "a", "x", ("let", "b", "x", "x"))), 7, "1"),
    "running, then a call": (x1(("let", "a", "x", ("let", "b", "x", ("call", "i", "x"))), i=i), 7, "1 1+4"),
    "length": (x1(("len", T("x"))), 7, "1 1+2 3+1"),
}

if __name__ == "__main__":
    bad = 0
    for name, (defs, x, want) in E.items():
        a = Run(program(defs, x)).run()
        have = " ".join(f"{e['values'] + e['calls']}+{e['growth']}" for e in a.events if e["check"]).replace("0+1", "1", 1)
        off = [] if have == want else [f"alive.py has {have}"]
        for L in (10**6, a.largest, a.largest - 1):
            doc = program(defs, x, L)
            code, rows, said = record(sys.argv[1], doc)
            d = differs(doc, rows, Run(doc).run()) if rows else said
            if d: off.append(d[:200])
        bad += bool(off)
        print("DIFFERENT" if off else "equal", f"{name}: {want} | largest_alive {a.largest}", *off)
    sys.exit(bool(bad))
