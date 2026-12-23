"""Tree of enum0383.py -> document (own encoder; names d, f, p, x; sites in preorder)."""
def document(kind, tree, start="T", grant=(10000, 10000), schedule="no-external-interruption", selection=("d", "entry", 1)):
    defs = {}
    def define(name, trees_envs):
        sites = {}
        def enc(t, env):
            s = "s%d" % len(sites); sites[s] = None; k = t[0]; e = lambda x: enc(x, env)
            if k == "lit": n = ["literal", {"0": "zero", "1": "one", "2": "two", "e": "empty", "none": "none"}[t[1]]]
            elif k == "unit": n = ["tuple", []]
            elif k == "var": n = ["local", env[t[1]]]
            elif k == "tuple": n = ["tuple", [e(x) for x in t[1:]]]
            elif k == "length": n = ["length", e(t[1])]
            elif k == "case": n = ["case", "c", t[1], e(t[2])]
            elif k == "rep": a = e(t[2]); n = ["prim", t[1], [a, a]]
            elif k == "prim": n = ["prim", t[1], [e(t[2]), e(t[3])]]
            elif k == "get": n = ["get", e(t[1]), e(t[2])]
            elif k == "let": n = ["let", e(t[1]), enc(t[2], [name + "." + s] + env)]
            elif k == "of": n = ["case_of", e(t[1]), "c", [[j, enc(b, ["%s.%s.b%d" % (name, s, i)] + env)] for i, (j, b) in enumerate(t[2])], None if t[3] is None else e(t[3])]
            elif k == "call": n = ["call", t[1], [e(x) for x in t[2:]]]
            sites[s] = n; return s
        ids = [enc(t, env) for t, env in trees_envs]; return sites, ids
    if kind == "main": sites, ids = define("d", [(tree, ["d.p"])])
    else:
        sites, ids = define("d", [(("call", "f", tree), ["d.p"])])
        if kind == "plain": s2, i2 = define("f", [(("var", 0), ["f.p"])]); defs["f"] = dict(parameters=["p"], root=i2[0], sites=s2)
        else:
            heads = [["con", "c", 0, [["var", "x"]]]] + ([["var", "x"]] if kind == "rule2" else [])
            bodies = [(("var", 0), ["f.r0.x"])] + ([(("lit", "1"), [])] if kind == "rule2" else [])
            s2, i2 = define("f", bodies); defs["f"] = dict(parameters=["p"], rules=[dict(patterns=[h], body=b) for h, b in zip(heads, i2)], sites=s2)
    defs["d"] = dict(parameters=["p"], root=ids[0], sites=sites)
    return dict(batch="REV", start=start, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=schedule, scope="serial-root"),
        pool={"zero": 0, "one": 1, "two": 2, "empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"]}, admissions={"h": "two"}, offered=["h"], grant=dict(W=grant[0], C=grant[1]),
        declarations=[["c", 2]], program=dict(entry="d", definitions=defs), selection=list(selection), builtin_pool=["empty", "none"])
