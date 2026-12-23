"""usage: two_levels.py REF BRANCH_ROOT   The author's four two-argument library definitions test a, then b. Own rewriting puts both tests in the heads and one literal none behind them."""
import collections, copy, io, contextlib, sys, json
sys.argv.append("x")
with contextlib.redirect_stdout(io.StringIO()): from repeat import F, look, pair, sg, odd, rng
def rewrite(d, name):
    d = copy.deepcopy(d); f = d["program"]["definitions"][name]; s = f["sites"]; pa, pb = f["parameters"]; root = s[f["root"]]; sites, rules = {}, []
    assert s[root[1]] == ["local", name + "." + pa] and root[4] is None
    def copy_body(k, m):
        n = copy.deepcopy(s[k]); sites[k] = n
        if n[0] == "local": n[1] = m[n[1]]
        for q in {"let": n[1:3], "tuple": n[1], "prim": n[-1], "call": n[-1], "case": n[3:], "get": n[1:], "length": n[1:]}.get(n[0], []) if n[0] not in ("local", "literal") else []: copy_body(q, m)
        if n[0] == "case_of": copy_body(n[1], m); [copy_body(b, m) for _, b in n[3]]; n[4] is None or copy_body(n[4], m)
        if n[0] in ("let", "case_of"): raise SystemExit("binder in a leaf: not handled")
    for i, (x, q) in enumerate(root[3]):
        t = s[q]; assert t[0] == "case_of" and s[t[1]] == ["local", name + "." + pb] and t[4] is None
        for j, (y, body) in enumerate(t[3]):
            r = "%s.r%d." % (name, len(rules)); copy_body(body, {"%s.%s.b%d" % (name, f["root"], i): r + "u", "%s.%s.b%d" % (name, q, j): r + "v"})
            rules.append(dict(patterns=[["con", root[2], x, [["var", "u"]]], ["con", t[2], y, [["var", "v"]]]], body=body))
    sites["other"] = ["literal", "none"]; d["pool"]["none"] = ["case", "option", 2, 0, "empty"]
    rules.append(dict(patterns=[["var", "x"], ["var", "y"]], body="other")); old = len(s)
    d["program"]["definitions"][name] = dict(parameters=[pa, pb], rules=rules, sites=sites); return d, old, len(sites)
for i, n in ((2, "frac_z_add"), (3, "frac_z_cmp"), (5, "frac_z_mul"), (8, "frac_z_sub")):
    key = "L%02d-valid" % i; o = json.loads(F[key + "-old", "input"])
    try: q, a, b = rewrite(o, n)
    except (SystemExit, KeyError) as e: print(n, "not rewritten:", repr(e)); continue
    author = len(json.loads(F[key + "-new", "input"])["program"]["definitions"][n]["sites"]); F[key + "2-old", "input"] = F[key + "-old", "input"]; F[key + "2-new", "input"] = json.dumps(q)
    print(n, "sites old/author/own", a, author, b, "| author's start: old", look(o)["paid"], "own", look(q)["paid"])
    c = collections.Counter(); bad = 0
    for j in range(40):
        args = [sg() if j % 4 else odd(), sg() if j % 5 else odd()]; u, w = pair(key + "2", ("t", *args), str(j)); right = [isinstance(v, tuple) and v[:2] == ("c", "zrow") for v in args]
        dl = u["paid"][0] - w["paid"][0]; c[tuple(right), dl] += 1; bad += u["out"] != w["out"] or u["paid"][1] != w["paid"][1]
    print("   40 own starts, (a in zrow, b in zrow), work saved:", dict(c), "faults", bad)
