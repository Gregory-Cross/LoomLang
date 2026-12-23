"""python3 long.py [TURNS] [--compare N] [--self] [--only a,b,c]: long loops of calls in last place between definitions, in constant memory.

a: two definitions hand each other swapped arguments. b: three definitions (by rules, with a let, with an analysis) hand on a tuple formed in
each turn. c: a row loop calls a column loop in last place, which calls the row loop back in last place. --self: the same loops with one
definition that calls itself, which the compiler has always run in one frame; it tests this script. Each runs at TURNS/10 and at TURNS (default
300000), the output streamed and only counted; then compiled and evaluator are compared by digest at N turns (default 3000), both observers.
Environment as for compare.py, and LOOM_RIG, the folder of rig.py. One JSON line for each run; exit 1 if anything is not as it must be."""
import argparse, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["LOOM_RIG"])
import rig                                                                                   # noqa: E402
from draw import define, L, V                                                                # noqa: E402

LESS = lambda x: ("sub", V(x), L("one"))
UNTIL = lambda x, more, done: ("of", ("compare", V(x), L("zero")), "order", [(2, "_", more)], done)
VAR = lambda x: ["var", x]


def swap(alone):
    def f(name, other):
        return define(name, ["n", "x", "y"], UNTIL("n", ("call", other, [LESS("n"), V("y"), V("x")]), ("tuple", [V("x"), V("y")])))
    main = define("main", ["n"], ("call", "f", [V("n"), L("one"), L("two")]))
    return dict(main=main, f=f("f", "f")) if alone else dict(main=main, f=f("f", "g"), g=f("g", "f"))


def fresh(alone):
    pair = lambda t: ("tuple", [("get", V(t), L("one")), ("get", V(t), L("zero"))])
    done = lambda t: ("tuple", [V(t), L("one")])
    con = [["con", "a", 1, [VAR("t")]], VAR("n")]
    f = define("f", ["c", "n"], rules=[(con, UNTIL("n", ("call", "f", [("case", "a", 1, pair("t")), LESS("n")]) if alone else ("call", "g", [LESS("n"), pair("t")]), done("t"))),
                                       ([VAR("c"), VAR("n")], V("c"))])
    main = define("main", ["n"], ("call", "f", [("case", "a", 1, L("pair")), V("n")]))
    if alone:
        return dict(main=main, f=f)
    g = define("g", ["n", "t"], ("let", "m", LESS("n"), ("let", "u", pair("t"), UNTIL("n", ("call", "h", [V("u"), V("m"), V("u")]), done("t")))))
    h = define("h", ["t", "n", "s"], UNTIL("n", ("let", "u", pair("s"), ("call", "f", [("case", "a", 1, V("u")), LESS("n")])), done("t")))
    return dict(main=main, f=f, g=g, h=h)


def nested(alone):
    """Rows of 100 turns: outer(i, m) -> inner(i, m, m) -> ... -> inner(i, 0, m) -> outer(i - 1, m)."""
    if alone:
        return dict(main=define("main", ["n"], ("call", "f", [V("n"), L("zero"), L("row")])),
                    f=define("f", ["i", "j", "m"], UNTIL("j", ("call", "f", [V("i"), LESS("j"), V("m")]), UNTIL("i", ("call", "f", [LESS("i"), V("m"), V("m")]), V("m")))))
    return dict(main=define("main", ["n"], ("call", "outer", [V("n"), L("row")])),
                outer=define("outer", ["i", "m"], UNTIL("i", ("call", "inner", [V("m"), LESS("i"), V("m")]), V("m"))),
                inner=define("inner", ["j", "i", "m"], UNTIL("j", ("call", "inner", [LESS("j"), V("i"), V("m")]), ("call", "outer", [V("i"), V("m")]))))


LOOPS = dict(a=swap, b=fresh, c=nested)


def start(kind, turns, alone):
    pool, n = {"zero": 0, "one": 1, "two": 2, "row": 100, "pair": ["tuple", ["one", "two"]]}, turns // 101 if kind == "c" else turns
    label = next((k for k, v in pool.items() if v == n), "in")
    pool[label] = n
    d = dict(batch="long", start="%s-%d%s" % (kind, turns, "-self" * alone), pool=pool, builtin_pool=[], admissions={"h": label}, offered=["h"], grant=dict(W=10**15, C=10**15),
             declarations=[["a", 2]], program=dict(entry="main", definitions=LOOPS[kind](alone)), selection=["main", "entry", 1],
             context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P",
                          schedule="no-external-interruption", scope="serial-root"))
    return rig.lab.raw(d)


def last(r):
    p = json.loads(r["tail"].rstrip(b"\n").rsplit(b"\n", 1)[-1]).get("projection", {})
    return p.get("result", p.get("stop", sorted(p)))


def balanced(live):
    return bool(live) and live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] > 0 and live["final_acquired"] == live["final_released"] \
        and not live["held_before_close"] and not live["backstop_releases"]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("turns", type=int, nargs="?", default=300000); a.add_argument("--compare", type=int, default=3000)
    a.add_argument("--self", action="store_true", dest="alone"); a.add_argument("--only", default="a,b,c")
    a, wrong = a.parse_args(), []

    def say(**k):
        print(json.dumps(k, ensure_ascii=False), flush=True)
    for kind in a.only.split(","):
        rss = []
        for turns in (a.turns // 10, a.turns):
            data = start(kind, turns, a.alone)
            r = rig.compiled(rig.image(data), data)
            live, value = r["live"] or {}, last(r)
            n = int(json.loads(data)["pool"].get("in", 0))
            want = ["⟨1,2⟩", "⟨2,1⟩"][n % 2] if kind == "a" else ["⟨⟨1,2⟩,1⟩", "⟨⟨2,1⟩,1⟩"][n % 2] if kind == "b" else 100
            faults = [w for w, ok in dict(exit=r["exit"] == 0, blocks=balanced(live), result=value == want).items() if not ok]
            rss.append(r["rss"])
            if len(rss) == 2 and rss[1] > rss[0] + 512:
                faults.append("rss grows")
            say(loop=kind, turns=turns, exit=r["exit"], lines=r["lines"], bytes=r["bytes"], seconds=r["seconds"], rss=r["rss"],
                live={k: live.get(k) for k in ("blocks_allocated", "blocks_freed", "final_acquired", "final_released", "held_before_close", "evidence")}, result=value, faults=faults, err=r["err"][-200:])
            wrong += [(kind, turns, f) for f in faults]
        data = start(kind, a.compare, a.alone)
        for o in rig.lab.OBSERVERS:
            x, y = rig.compiled(rig.image(data), data, o), rig.evaluator(data, o)
            same = (x["exit"], x["bytes"], x["sha256"]) == (y["exit"], y["bytes"], y["sha256"]) and x["exit"] == 0 and x["lines"] > a.compare
            say(loop=kind, compare=a.compare, observer=o, equal=same, compiled=[x["exit"], x["lines"], x["bytes"], x["sha256"][:16], last(x), x["rss"]],
                evaluator=[y["exit"], y["lines"], y["bytes"], y["sha256"][:16], last(y) if y["exit"] == 0 else y["err"][-200:], y["rss"]])
            wrong += [] if same else [(kind, a.compare, o)]
    say(wrong=wrong)
    return int(bool(wrong))


if __name__ == "__main__":
    sys.exit(main())
