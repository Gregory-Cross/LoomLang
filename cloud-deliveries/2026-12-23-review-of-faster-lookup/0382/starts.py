"""Own programs. doc(...) makes one edition 3 document."""
POOL = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "n0": 0, "n1": 1, "n2": 2, "n3": 3, "n4": 4, "n5": 5, "n6": 6, "n7": 7, "n9": 9,
 "a0": ["case", "a", 3, 0, "e"], "a05": ["case", "a", 3, 0, "n5"], "a10": ["case", "a", 3, 1, "a0"], "a13": ["case", "a", 3, 1, "n3"], "a14": ["case", "a", 3, 1, "n4"],
 "a27": ["case", "a", 3, 2, "n7"], "a127": ["case", "a", 3, 1, "a27"], "a26": ["case", "a", 3, 2, "n6"], "a126": ["case", "a", 3, 1, "a26"], "a1126": ["case", "a", 3, 1, "a126"], "b4": ["case", "b", 1, 0, "n4"]}
def doc(start, defs, inp, W, C, sel, pool=None, decl=None, entry="d"):
    return dict(batch="REV", start=start, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b",
        program="P-" + start, schedule="no-external-interruption", scope="serial-root"), pool=dict(pool or POOL), admissions={"h": inp}, offered=["h"], grant=dict(W=W, C=C),
        declarations=decl or [["a", 3], ["b", 1]], program=dict(entry=entry, definitions=defs), selection=sel, builtin_pool=["e", "none"])
L = lambda x: ["local", x]; K = lambda x: ["literal", x]; V = lambda x: ["var", x]; A = lambda j, *p: ["con", "a", j, list(p)]
rule = lambda body, *p: dict(patterns=list(p), body=body)
defn = lambda root, sites, *ps: dict(parameters=list(ps), root=root, sites=sites)
ruled = lambda sites, ps, *rs: dict(parameters=ps, rules=list(rs), sites=sites)
def five():
    P1 = dict(d=defn("t", dict(t=["tuple", ["c1", "c2", "c3"]], c1=["call", "f", ["x1"]], c2=["call", "f", ["x2"]], c3=["call", "f", ["x3"]], x1=L("d.p"), x2=K("a127"), x3=K("n5")), "p"),
        f=ruled(dict(nine=K("n9"), v=L("f.r1.v"), y=L("f.r2.y")), ["q"], rule("nine", A(1, A(0))), rule("v", A(1, V("v"))), rule("y", V("y"))))
    P2 = dict(d=defn("l", dict(l=["let", "c1", "c2"], c1=["call", "g", ["x1"]], c2=["call", "g", ["x2"]], x1=L("d.p"), x2=L("d.l")), "p"),
        g=ruled(dict(v=L("g.r0.v"), nine=K("n9")), ["q"], rule("v", A(1, V("v"))), rule("nine", A(1, A(0)))))
    P3 = dict(d=defn("t", dict(t=["tuple", ["c1", "c2", "c3", "c4"]], c1=["call", "h", ["x1", "y1"]], c2=["call", "h", ["x2", "y2"]], c3=["call", "h", ["x3", "y3"]], c4=["call", "h", ["x4", "y4"]],
          x1=L("d.p"), y1=L("d.p"), x2=K("n5"), y2=L("d.p"), x3=K("a13"), y3=K("a14"), x4=K("a13"), y4=K("n5")), "p"),
        h=ruled(dict(b0=L("h.r0.y"), b1=L("h.r1.x"), b2=["prim", "add", ["u", "w"]], u=L("h.r2.u"), w=L("h.r2.w"), b3=["tuple", ["x", "y"]], x=L("h.r3.x"), y=L("h.r3.y")), ["q0", "q1"],
          rule("b0", A(0), V("y")), rule("b1", V("x"), A(0)), rule("b2", A(1, V("u")), A(1, V("w"))), rule("b3", V("x"), V("y"))))
    P4 = dict(d=defn("l", dict(l=["let", "c1", "m"], m=["let", "c2", "c3"], c1=["call", "k", ["x1"]], c2=["call", "k", ["x2"]], c3=["call", "k", ["x3"]], x1=L("d.p"), x2=L("d.l"), x3=L("d.m")), "p"),
        k=ruled(dict(b0=["tuple", ["v", "vv"]], v=L("k.r0.v"), vv=L("k.r0.v"), b1=L("k.r1.v"), b2=K("n9"), b3=["case", "a", 1, "z"], z=L("k.r3.z")), ["q"],
          rule("b0", A(1, A(1, A(1, V("v"))))), rule("b1", A(1, A(1, V("v")))), rule("b2", A(0)), rule("b3", V("z"))))
    P5 = dict(d=defn("t", dict(t=["tuple", ["c1", "five"]], c1=["call", "m", ["c2", "x2"]], c2=["call", "m", ["x1", "y1"]], x1=L("d.p"), y1=K("b4"), x2=L("d.p"), five=K("n5")), "p"),
        m=ruled(dict(b0=L("m.r0.y"), b1=L("m.r1.y"), b2=L("m.r2.w")), ["q0", "q1"], rule("b0", A(0), V("y")), rule("b1", A(1, A(0)), V("y")), rule("b2", V("x"), ["con", "b", 0, [V("w")]])))
    return [doc("P1", P1, "a10", 30, 10, ["d", "t", 1]), doc("P2", P2, "a10", 10, 2, ["g", "v", 1]), doc("P3", P3, "a0", 100, 20, ["h", "b2", 1]),
            doc("P4", P4, "a1126", 16, 3, ["k", "b3", 2]), doc("P5", P5, "a05", 9, 0, ["d", "c1", 1])]
