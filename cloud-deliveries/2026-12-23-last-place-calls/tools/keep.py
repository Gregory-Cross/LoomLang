"""keep.py OUT.json : the starts of the kept test a1_hand.py, with the digests of the evaluator's streams and the frames that frames.py counts.
Needs LOOM_EVALUATOR. The programs are written here by hand; nothing of the compiler is read."""
import hashlib, json, sys
import frames
from draw import define, L, V
POOL = {"zero": 0, "one": 1, "two": 2, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}
VAR, LESS = lambda x: ["var", x], ("sub", V("n"), L("one"))
MORE = lambda go, done: ("of", ("compare", V("n"), L("zero")), "order", [(2, "_", go)], done)
CALL = lambda f, *a: ("call", f, list(a))


def start(name, value, W=100000, C=100000, **definitions):
    entry = next(iter(definitions))
    label = next((k for k, v in POOL.items() if v == value), "in")
    return dict(batch="H1", start=name, pool={**POOL, label: value}, builtin_pool=["e", "none"], admissions={"h": label}, offered=["h"], grant=dict(W=W, C=C),
                declarations=[["a", 2]], program=dict(entry=entry, definitions=definitions), selection=[entry, "entry", 1],
                context=dict(admission="A0", admission_map="M" + name, build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P" + name,
                             schedule="no-external-interruption", scope="serial-root"))


def main(e):
    return define("d", ["p"], e)


# f hands the binder of a let, a new number and its parameter to g, and g hands two of its three parameters back in another order.
F = define("f", ["n", "s"], MORE(("let", "v", ("add", V("s"), V("n")), CALL("g", V("v"), LESS, V("n"))), V("s")))
G = define("g", ["s", "n", "k"], CALL("f", V("n"), V("s")))
FIELD = main(("tuple", [CALL("f", V("p"), L("zero")), V("p")]))
STARTS = [
    start("pass-on", 3, d=FIELD, f=F, g=G),
    start("hundred", 100, d=FIELD, f=F, g=G),
    start("no-turn", 0, d=FIELD, f=F, g=G),
    # The first argument of a call waits while the group runs, and a let and a subject wait for it too.
    start("waits", 2, d=main(CALL("k", V("p"), CALL("f", V("p"), L("one")), ("let", "x", CALL("g", L("zero"), V("p"), V("p")), V("x")))), f=F, g=G,
          k=define("k", ["a", "b", "c"], ("of", CALL("f", V("b"), V("a")), "option", [], ("tuple", [V("c")])))),
    # By rules: a head with two variables from one argument's inside, one member that hands to itself by a jump and to the other by the driver.
    start("by-rules", 4, d=main(("tuple", [CALL("r", ("case", "a", 1, ("tuple", [V("p"), L("one")])), V("p"))])),
          r=define("r", ["c", "n"], rules=[([["con", "a", 1, [VAR("t")]], VAR("n")], MORE(CALL("q", LESS, ("get", V("t"), L("one")), V("t")), V("t"))), ([VAR("c"), VAR("n")], CALL("q", V("n"), V("n"), V("c")))]),
          q=define("q", ["n", "x", "t"], MORE(CALL("r", ("case", "a", 0, V("t")), LESS), MORE(CALL("q", V("n"), V("x"), V("t")), ("tuple", [V("x"), V("t")]))))),
    # The value is a none that no event formed. The caller's record names the call that waits, whatever came between.
    start("bare-none", 2, d=main(("tuple", [CALL("f", V("p"))])), f=define("f", ["n"], MORE(CALL("g", V("n"), V("n")), ("of", V("n"), "option", [], L("one")))),
          g=define("g", ["m", "n"], CALL("f", LESS))),
    # The entry is a member: called in last place, and by a call that waits. Another call leaves the group for a definition that returns.
    start("entry-in-it", 3, d=main(("of", ("compare", V("p"), L("zero")), "order", [(2, "_", CALL("f", V("p"), ("sub", V("p"), L("one"))))], CALL("h", V("p"), L("two")))),
          f=define("f", ["m", "n"], ("let", "x", CALL("h", V("n"), V("n")), CALL("d", V("n")))), h=define("h", ["a", "b"], ("tuple", [V("b"), V("a")]))),
    # Each turn waits for a chain of its own: the frames of calls and the calls that need none go together.
    start("deep", 40, d=FIELD, f=define("f", ["n", "s"], MORE(CALL("g", ("add", CALL("f", LESS, V("s")), L("one")), L("zero")), V("s"))), g=define("g", ["s", "n"], CALL("f", V("n"), V("s")))),
    # f hands to g, and g waits for f: half of the frames of before.
    start("half", 50, d=FIELD, f=define("f", ["n", "s"], MORE(CALL("g", V("s"), V("n")), V("s"))), g=define("g", ["s", "n"], ("add", CALL("f", LESS, V("s")), L("one")))),
    # The 64th frame hands over: h has its place.
    start("at-the-limit", 62, d=FIELD, f=define("f", ["n", "s"], MORE(CALL("g", V("s"), V("n")), CALL("h", V("s")))), g=define("g", ["s", "n"], ("add", CALL("f", LESS, V("s")), L("one"))),
          h=define("h", ["x"], V("x"))),
]


def cuts(s):
    """The same start with exactly the grant of each payment around its first two calls in last place, and with one less."""
    sums, calls = [], 0
    for line in frames.record(s, "ordinary").splitlines():
        e = json.loads(line)
        if e.get("kind") == "private-event":
            calls += e["event"] == "call"
            sums.append((e["committed_pair"], calls))
    seen = set()
    for (w, c), k in sums:
        if k in (1, 2, 3):
            for W, C in ((w, 100000), (w - 1, 100000), (100000, c), (100000, c - 1)):
                key = ("W%d" % W if C == 100000 else "C%d" % C)
                if min(W, C) >= 0 and key not in seen and (C == 100000 or W == 100000):
                    seen.add(key)
                    yield dict(s, start="cut-%s-%s" % (s["start"], key), grant=dict(W=W, C=C))


if __name__ == "__main__":
    rows = []
    for s in [*STARTS, *cuts(STARTS[0]), *cuts(STARTS[4])]:
        lines = {o: frames.record(s, o) for o in ("ordinary", "linked-exact")}
        assert all(b'"kind":"pre-entry"' not in b for b in lines.values()), s["start"]
        deep, jumps = frames.depths(s, lines["ordinary"], False)
        old, _ = frames.depths(s, lines["ordinary"], True)
        assert deep <= frames.LIMIT
        rows.append(dict(name=s["start"], start=s, frames=deep, frames_before=min(old, 65), jumps=jumps, streams={o: dict(lines=b.count(b"\n"), sha256=hashlib.sha256(b).hexdigest()) for o, b in lines.items()}))
    open(sys.argv[1], "wb").write(frames.written(rows).encode())
    print(json.dumps({r["name"]: [r["frames_before"], r["frames"], r["jumps"], r["streams"]["ordinary"]["lines"]] for r in rows if not r["name"].startswith("cut")}), len(rows))
