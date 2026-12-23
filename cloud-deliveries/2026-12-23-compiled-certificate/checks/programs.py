"""Programs with loops, recursion, sharing, rules and lets: what the contributor's checker does not know. Each returns a start of a3b-pair."""


def start(name, definitions, value, W=100000, C=100000, declarations=(), stop="no-external-interruption", select=None):
    entry = next(iter(definitions))
    pool = {"zero": 0, "one": 1, "five": 5}  # no two entries hold one value
    label = {0: "zero", 1: "one", 5: "five"}.get(value, "in")
    return dict(batch="C", start=name, pool={**pool, label: value}, builtin_pool=[], admissions={"h": label}, offered=["h"], grant=dict(W=W, C=C),
                declarations=[list(d) for d in declarations], program=dict(entry=entry, definitions=definitions), selection=select or [entry, "entry", 1],
                context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop, scope="serial-root"))


def tree(parameters, root, **sites):
    return dict(parameters=parameters, root=root, sites=sites)


TEST = dict(t=["prim", "compare", ["a", "z"]], a=["local", "f.n"], z=["literal", "zero"])


def loop(value=3, **k):
    """f(n, s) = if n > 0 then f(n - 1, s + n) else s: a self tail call."""
    return start("loop", dict(d=tree(["p"], "c", c=["call", "f", ["x", "y"]], x=["local", "d.p"], y=["literal", "zero"]), f=tree(
        ["n", "s"], "r", r=["case_of", "t", "order", [[2, "again"]], "s0"], **TEST, s0=["local", "f.s"], again=["call", "f", ["m", "u"]], m=["prim", "sub", ["m1", "m2"]],
        m1=["local", "f.n"], m2=["literal", "one"], u=["prim", "add", ["u1", "u2"]], u1=["local", "f.s"], u2=["local", "f.n"])), value, **k)


def deep(value=3, **k):
    """f(n) = if n > 0 then n + f(n - 1) else 0: a frame for each call."""
    return start("deep", dict(d=tree(["p"], "c", c=["call", "f", ["x"]], x=["local", "d.p"]), f=tree(
        ["n"], "r", r=["case_of", "t", "order", [[2, "keep"]], "s0"], **TEST, s0=["literal", "zero"], keep=["let", "again", "sum"], sum=["prim", "add", ["m0", "k"]], m0=["local", "f.n"],
        k=["local", "f.keep"], again=["call", "f", ["m"]], m=["prim", "sub", ["m1", "m2"]], m1=["local", "f.n"], m2=["literal", "one"])), value, **k)


def rules(value=3, **k):
    """A list of `value` ones by rules, taken apart again by a head with two tags, and an arm that keeps its variable while it calls."""
    con = lambda *x: ["con", *x]
    return start("rules", dict(
        d=tree(["p"], "c", c=["call", "g", ["l", "q"]], l=["call", "f", ["x"]], x=["local", "d.p"], q=["local", "d.p"]),
        f=tree(["n"], "r", r=["case_of", "t", "order", [[2, "cons"]], "nil"], **TEST, nil=["case", "list", 0, "e"], e=["tuple", []], cons=["case", "list", 1, "rest"], rest=["call", "f", ["m"]],
               m=["prim", "sub", ["m1", "m2"]], m1=["local", "f.n"], m2=["literal", "one"]),
        g=dict(parameters=["l", "q"], rules=[dict(patterns=[con("list", 1, [con("list", 1, [["var", "t"]])]), ["var", "k"]], body="b0"),
                                             dict(patterns=[con("list", 0, []), ["var", "k"]], body="b1"), dict(patterns=[["var", "a"], ["var", "k"]], body="b2")],
               sites=dict(b0=["call", "g", ["b0a", "b0b"]], b0a=["local", "g.r0.t"], b0b=["prim", "add", ["b0c", "b0d"]], b0c=["local", "g.r0.k"], b0d=["literal", "one"],
                          b1=["local", "g.r1.k"], b2=["tuple", ["b2a", "b2b"]], b2a=["local", "g.r2.k"], b2b=["local", "g.r2.a"]))), value, declarations=[("list", 2)], **k)


def itself(value=3, **k):
    """d(p) = if p > 0 then d(p - 1) else [p, p + p] with one shared operand: the entry loops in its own frame."""
    return start("itself", dict(d=tree(["p"], "r", r=["case_of", "t", "order", [[2, "again"]], "s"], t=["prim", "compare", ["a", "z"]], a=["local", "d.p"], z=["literal", "zero"], again=["call", "d", ["m"]],
                                       m=["prim", "sub", ["m1", "m2"]], m1=["local", "d.p"], m2=["literal", "one"], s=["tuple", ["s1", "s2"]], s1=["local", "d.p"], s2=["prim", "add", ["s3", "s3"]],
                                       s3=["let", "s4", "s5"], s4=["literal", "five"], s5=["local", "d.s3"])), value, **k)


ALL = (loop, deep, rules, itself)
