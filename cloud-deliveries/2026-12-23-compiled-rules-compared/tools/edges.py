"""python3 edges.py    programs at edges that a draw doesn't reach, written by hand. Both observers, both modes."""
import json, sys
import rig

E3 = lambda **k: dict(batch="CR", start=k.pop("start"), context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b",
                      program="P0", schedule="no-external-interruption", scope="serial-root"), pool=k.pop("pool"), admissions=dict(h=k.pop("offer", "v")), offered=["h"], grant=dict(W=100000, C=100000),
                      declarations=k.pop("choices", [["c", 3]]), program=dict(entry="d", definitions=k.pop("defs")), selection=k.pop("select", ["d", "entry", 1]), builtin_pool=["e", "none"])
POOL = {"v": 7, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}
V, L = lambda x: ["var", x], lambda x: ["local", x]
con = lambda j, *p: ["con", "c", j, list(p)]


def nest(n, leaf="v"):
    p = dict(POOL)
    for i in range(n):
        p[f"k{i}"] = ["case", "c", 3, i % 3, f"k{i-1}" if i else leaf]
    return p


def tower(n, end):
    p = end
    for i in range(n):
        p = ["con", "c", i % 3, [p]]
    return p


def one_call(f, n=1, args=None):
    s = {"n0": ["call", "f", [f"a{i}" for i in range(n)]]}
    s.update({f"a{i}": (args[i] if args else L("d.p")) for i in range(n)})
    return dict(d=dict(parameters=["p"], root="n0", sites=s), f=f)


def programs():
    for n in (1, 20, 27):
        for miss in (0, 1):
            f = dict(parameters=["q"], rules=[dict(patterns=[tower(n, V("x"))], body="n0"), dict(patterns=[V("x")], body="n1")], sites=dict(n0=L("f.r0.x"), n1=L("f.r1.x")))
            yield f"a head {n} deep, {'one tag short' if miss else 'fits'}", E3(start=f"deep-{n}-{miss}", pool=nest(n - miss), offer=f"k{n-1-miss}" if n > miss else "v", defs=one_call(f))
    for n in (30, 150):
        names = [f"p{i}" for i in range(n)]
        f = dict(parameters=names, rules=[dict(patterns=[V(f"x{i}") for i in range(n - 1)] + [con(1, V("y"))], body="n0"), dict(patterns=[V(f"x{n-1-i}") for i in range(n)], body="n1")],
                 sites=dict(n0=L("f.r0.y"), n1=["tuple", ["n2", "n3"]], n2=L("f.r1.x0"), n3=L(f"f.r1.x{n-1}")))
        yield f"{n} parameters", E3(start=f"wide-{n}", pool=dict(POOL, w=["case", "c", 3, 1, "v"]), defs=one_call(f, n, [["literal", ["v", "e", "none"][i % 3]] for i in range(n - 1)] + [["literal", "w"]]))
        yield f"{n} parameters, last fails", E3(start=f"wide-{n}-l", pool=dict(POOL, w=["case", "c", 3, 2, "v"]), defs=one_call(f, n, [["literal", ["v", "e", "none"][i % 3]] for i in range(n - 1)] + [["literal", "w"]]))
    n = 300
    f = dict(parameters=["q"], rules=[dict(patterns=[["con", "many", i, [V("x")]]], body=f"n{i}") for i in range(n)] + [dict(patterns=[V("x")], body="z")],
             sites={**{f"n{i}": L(f"f.r{i}.x") for i in range(n)}, "z": L(f"f.r{n}.x")})
    for j in (0, 299, 300):
        yield f"300 rules, number {j}", E3(start=f"many-{j}", pool=dict(POOL, w=["case", "many", 301, j, "v"]), offer="w", choices=[["many", 301]], defs=one_call(f))
    # a loop of 500 turns: counts down a natural by an analysis of order, and the heads change with it
    f = dict(parameters=["s", "n"], rules=[dict(patterns=[["con", "order", 2, []], V("n")], body="z"), dict(patterns=[["con", "order", 1, [V("u")]], V("n")], body="t"), dict(patterns=[V("s"), V("n")], body="a")],
             sites=dict(z=L("f.r0.n"), t=["literal", "e"], a=["call", "f", ["b", "g"]], b=["prim", "compare", ["i", "j"]], i=["literal", "o"], j=L("f.r2.n"), g=["prim", "sub", ["k", "l"]], k=L("f.r2.n"), l=["literal", "o"]))
    yield "a loop of 500 turns", E3(start="loop-500", pool=dict(POOL, big=500, o=1, lt=["case", "order", 3, 0, "e"]), defs=one_call(f, 2, [["literal", "lt"], ["literal", "big"]]))
    long = "x" * 5000
    f = dict(parameters=[long], rules=[dict(patterns=[con(0, V(long))], body=long + "1"), dict(patterns=[V(long + "2")], body="n1")], sites={long + "1": L(f"f.r0.{long}"), "n1": L(f"f.r1.{long}2")})
    yield "names of 5,000 letters", E3(start="long-names", pool=nest(1), offer="k0", defs=one_call(f))
    # the entry itself is called from a rule, and calls again
    f = dict(parameters=["q"], rules=[dict(patterns=[con(1, V("x"))], body="n0"), dict(patterns=[V("x")], body="n1")], sites=dict(n0=["call", "d", ["n2"]], n2=L("f.r0.x"), n1=L("f.r1.x")))
    yield "a rule calls the entry", E3(start="entry-again", pool=dict(POOL, a=["case", "c", 3, 1, "b"], b=["case", "c", 3, 1, "v"]), offer="a", defs=one_call(f))
    for depth in (61, 62, 63, 64):  # the entry, f, and `depth` waiting calls
        f = dict(parameters=["q"], rules=[dict(patterns=[con(0, V("x"))], body="n0"), dict(patterns=[con(1, V("x"))], body="n0b"), dict(patterns=[con(2, V("x"))], body="n0c"), dict(patterns=[V("x")], body="n1")],
                 sites=dict(n0=["tuple", ["a0"]], a0=["call", "f", ["b0x"]], b0x=L("f.r0.x"), n0b=["tuple", ["a1"]], a1=["call", "f", ["b1x"]], b1x=L("f.r1.x"), n0c=["tuple", ["a2"]], a2=["call", "f", ["b2x"]], b2x=L("f.r2.x"), n1=L("f.r3.x")))
        yield f"{depth + 1} frames of rules", E3(start=f"frames-{depth}", pool=nest(depth - 1), offer=f"k{depth-2}", defs=one_call(f))
    # one spelling for an arm's variable and a head's: f.r0.b0
    for read in ("arm", "head"):
        f = dict(parameters=["q"], rules=[dict(patterns=[V("b0" if read == "head" else "z")], body="r0" if read == "arm" else "m0")],
                 sites=dict(r0=["case_of", "s", "c", [[0, "m"]], "o"], s=L("f.r0.z"), m=L("f.r0.b0"), o=["literal", "e"]) if read == "arm" else dict(m0=L("f.r0.b0")))
        yield f"the spelling f.r0.b0, of the {read}", E3(start=f"spelling-{read}", pool=nest(1), offer="k0", defs=one_call(f))
    # a rule's operand is one site twice, and in it a self-call
    f = dict(parameters=["q"], rules=[dict(patterns=[con(0, V("x"))], body="n0"), dict(patterns=[con(1, V("x"))], body="k0"), dict(patterns=[con(2, V("x"))], body="j0"), dict(patterns=[V("x")], body="n1")],
             sites=dict(n0=["prim", "add", ["c0", "c0"]], c0=["call", "f", ["x0"]], x0=L("f.r0.x"), k0=["call", "f", ["x1"]], x1=L("f.r1.x"), j0=["prim", "sub", ["c2", "l2"]], c2=["call", "f", ["x2"]], x2=L("f.r2.x"), l2=["literal", "v"], n1=L("f.r3.x")))
    yield "a self-call as an operand written once", E3(start="shared-self", pool=nest(9), offer="k8", defs=one_call(f))
    # every rule but the last dead, and faults in dead rules
    f = dict(parameters=["q"], rules=[dict(patterns=[V("x")], body="n0"), dict(patterns=[con(0, V("x"))], body="n1")], sites=dict(n0=L("f.r0.x"), n1=["length", "n2"], n2=["case_of", "n3", "c", [], "n4"], n3=L("f.r1.x"), n4=L("f.r1.x")))
    yield "an analysis as an operand in a dead rule", E3(start="dead-screen", pool=nest(1), offer="k0", defs=one_call(f), select=["f", "n1", 1])
    g = json.loads(json.dumps(f)); g["rules"].reverse(); g["sites"] = json.loads(json.dumps(g["sites"]).replace("f.r0", "f.rX").replace("f.r1", "f.r0").replace("f.rX", "f.r1"))
    yield "the same in a live rule", E3(start="live-screen", pool=nest(1), offer="k0", defs=one_call(g))


if __name__ == "__main__":
    bad = 0
    for name, d in programs():
        try:
            faults, refs = rig.compare(rig.raw(d))
        except Exception as e:
            faults, refs = [("", "", repr(e)[:300])], {"ordinary": (None, b"", b"")}
        r = refs["ordinary"]
        bad += bool(faults)
        print(f"{name}: evaluator exit {r[0]}, {r[1].count(bytes([10]))} lines;", "equal" if not faults else f"DIFFERENT {len(faults)} {faults[0][2][:260]}")
    print(bad, "with a difference")
