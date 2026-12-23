"""5,000 start documents, drawn for this review. draw.document(i, starts) -> exact bytes. starts: the committed starts (draw.committed(REPO)).
i mod 10: 0-3 trees of edition 3 with rules, calls and stops (the trees of shared/draw_earlier.py, rules added here); 4-6 the same with one to
three faults; 7-9 a committed start of any profile, changed. Names with equal Hashtbl.hash are put in for a third of the documents."""
import copy, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "shared")); import draw_earlier
PAIRS = [['n014912', 'n034610'], ['n005881', 'n079659'], ['n038587', 'n081326'], ['n075376', 'n086468'], ['n023706', 'n089052'], ['n102380', 'n128275'], ['n063282', 'n136214'], ['n104676', 'n138816'], ['n047746', 'n144791'], ['n032112', 'n148458'], ['n081940', 'n150899'], ['n028870', 'n165669'], ['n157263', 'n165726'], ['n112572', 'n168772'], ['n034686', 'n170233'], ['n081417', 'n181689'], ['n050968', 'n186392'], ['n043472', 'n202620'], ['n159365', 'n213188'], ['n120455', 'n213239'], ['n106285', 'n220557'], ['n122276', 'n220666'], ['n031771', 'n222844'], ['n095558', 'n222965'], ['n163416', 'n227503'], ['n009665', 'n232904'], ['n170706', 'n246978'], ['n246323', 'n258882'], ['n232986', 'n267387'], ['n118902', 'n280195']]
def committed(repo):
    out = []
    for f in "b2 b3 b4 b6 b8 b13 b14 a3b b15".split():
        out += json.load(open("%s/reference/ocaml/%s-program-starts.json" % (repo, f)))
    return out + json.load(open(repo + "/reference/ocaml/b13-author-starts.json"))
def refs(n):
    """positions of the site names in a node: a list of (container, index)"""
    k = n[0]; r = []
    if k in ("let", "get", "sum", "subtract"): r = [(n, j) for j in range(1, len(n))]
    elif k in ("prim", "call"): r = [(n[2], j) for j in range(len(n[2]))]
    elif k == "tuple": r = [(n[1], j) for j in range(len(n[1]))]
    elif k == "length": r = [(n, 1)]
    elif k == "case": r = [(n, 3)]
    elif k == "for": r = [(n, j) for j in range(1, len(n)) if isinstance(n[j], str)]
    elif k == "case_of":
        r = [(n, 1)] + [(b, 1) for b in n[3]] + ([(n, 4)] if len(n) > 4 and n[4] else [])
    return [(c, j) for c, j in r if isinstance(c[j], str)]
def rename(doc, old, new, d):
    """a site's name, everywhere in one definition and in the selections"""
    D = doc["program"]["definitions"][d]; D["sites"] = {new if k == old else k: v for k, v in D["sites"].items()}
    for n in D["sites"].values():
        for c, j in refs(n):
            if c[j] == old: c[j] = new
        if n[0] == "local" and (n[1] == d + "." + old or n[1].startswith(d + "." + old + ".")): n[1] = d + "." + new + n[1][len(d + "." + old):]
    if D.get("root") == old: D["root"] = new
    for r in D.get("rules", []):
        if r["body"] == old: r["body"] = new
    s = doc.get("selection"); t = doc["context"].get("schedule")
    for x in (s, t["selection"] if isinstance(t, dict) else None):
        if x and x[0] == d and x[1] == old: x[1] = new
def rules(r, doc):
    defs = doc["program"]["definitions"]; pool = doc["pool"]; choices = [(c, n) for c, n in doc["declarations"]] + [("option", 2), ("order", 3), ("truth", 2)]
    f = "rf%d" % r.randrange(3); arity = r.randint(1, 3); rs, sites = [], {}; lits = list(pool)
    for q in range(r.randint(1, 5)):
        names = []
        def pat(d):
            if d <= 0 or r.random() < .45: x = r.choice("xyz") + (str(len(names)) if r.random() < .97 else ""); names.append(x); return ["var", x]
            c, n = r.choice(choices); return ["con", c, r.randrange(n), [pat(d - 1)] if r.random() < .8 else []]
        ps = [pat(r.randint(0, 3)) for _ in range(arity)]; b = "u%d" % q
        if names and r.random() < .75: sites[b] = ["local", "%s.r%d.%s" % (f, q, r.choice(names))]
        elif r.random() < .5: sites[b] = ["literal", r.choice(lits)]
        else: sites[b] = ["tuple", [b + "a", b + "b"]]; sites[b + "a"] = ["literal", r.choice(lits)]; sites[b + "b"] = ["local", "%s.r%d.%s" % (f, q, r.choice(names))] if names else ["literal", r.choice(lits)]
        rs.append(dict(patterns=ps, body=b))
    new = {f: dict(parameters=["q%d" % j for j in range(arity)], rules=rs, sites=sites)}
    keys = list(defs); at = r.randint(0, len(keys))
    doc["program"]["definitions"] = {k: v for k, v in [*list(defs.items())[:at], *new.items(), *list(defs.items())[at:]]}
    leaves = [(d, k) for d in keys for k, n in defs[d]["sites"].items() if n[0] in ("literal", "local")]
    for j, (d, k) in enumerate(r.sample(leaves, min(len(leaves), r.randint(1, 3)))):     # a leaf becomes the first argument of a call
        S = defs[d]["sites"]; S["g%da" % j] = S[k]
        for m in range(1, arity): S["g%d%d" % (j, m)] = ["literal", r.choice(lits)]
        S[k] = ["call", f, ["g%da" % j] + ["g%d%d" % (j, m) for m in range(1, arity)]]
def fault(r, doc):
    """one change, usually a refusal. Returns a change of the text, or None."""
    P = doc["program"]; D = P["definitions"]; d = r.choice(list(D)); T = D[d]; S = T["sites"]
    use = [x for n in S.values() for x in refs(n)]; k = r.randrange(24); names = list(S)
    if k == 0 and use: c, j = r.choice(use); c[j] = "missing"
    elif k == 1 and len(use) > 1: (c, j), (e, m) = r.sample(use, 2); c[j] = e[m]           # a place used twice
    elif k == 2: S["extra"] = ["literal", r.choice(list(doc["pool"]))]                       # a place never reached
    elif k == 3 and T["parameters"]: T["parameters"].append(T["parameters"][0])
    elif k == 4:
        for n in S.values():
            if n[0] == "call": n[1] = r.choice(["nowhere", *D]); break
    elif k == 5:
        for n in S.values():
            if n[0] == "local": n[1] = r.choice([n[1] + "x", "z.z", n[1].split(".")[0] + ".p9"]); break
    elif k == 6:
        for n in S.values():
            if n[0] == "case_of" and n[3]: n[3].append([r.choice([n[3][0][0], 7]), n[3][0][1] if r.random() < .5 else "extra2"]); S.setdefault("extra2", ["literal", r.choice(list(doc["pool"]))]) ; break
    elif k == 7 and T["parameters"] and names: T["parameters"][0] = r.choice(names)
    elif k == 8: P["entry"] = r.choice(["nowhere", *D])
    elif k == 9: doc["offered"] = doc["offered"] * 2
    elif k == 10 and isinstance(doc["declarations"], list) and doc["declarations"]: doc["declarations"].append(copy.deepcopy(r.choice(doc["declarations"])))
    elif k == 11: doc["selection"] = [r.choice(["nowhere", d]), r.choice(["nowhere", "entry", *names]), r.choice([0, 1, 1, 3])]
    elif k == 12: doc["context"]["schedule"] = dict(selection=[r.choice([d, "nowhere"]), r.choice(["entry", "nowhere", *names]), r.choice([0, 1, 1, 2])], after=r.choice(["before-quote", "hold", "commit"]), cause="why")
    elif k == 13:
        for n in S.values():
            if n[0] == "literal": n[1] = "nopool"; break
    elif k == 14 and names: n = r.choice(names); S[n] = r.choice([["let", n, n], ["call", d, [n]], ["wrong", 1], ["tuple", names[:2] * 2], ["prim", "add", [n, names[0]]]])
    elif k == 15: doc["grant"] = dict(W=r.randint(0, 12), C=r.randint(0, 4))
    elif k == 16: doc["admissions"] = {h: "nopool" for h in doc["admissions"]}
    elif k == 17: doc.pop(r.choice(list(doc)))
    elif k == 18: P["definitions"] = {}
    elif k == 19: D["twin"] = copy.deepcopy(T)
    elif k == 20: a, b = '"program"', '"batch"'; return lambda t: t.replace(a, b, 1)                        # a repeated member of the document
    elif k == 21 and names: a = json.dumps(r.choice(names), ensure_ascii=False); return lambda t: t.replace('"sites":{', '"sites":{%s:["literal","nopool"],' % a, 1)
    elif k == 22 and len(D) > 1: a, b = r.sample([json.dumps(x, ensure_ascii=False) for x in D], 2); return lambda t: t.replace(a + ":{", b + ":{")
    elif k == 23: q = r.random(); return lambda t: t[:int(len(t) * q)]                                       # refused half way
def document(i, starts):
    r = random.Random("lookup-%d" % i); m = i % 10
    if m < 7:
        doc = draw_earlier.document(i, 41)
        if doc["context"]["descriptors"]["profile"] == "a3b-pair" and r.random() < .7: rules(r, doc)
        if r.random() < .33:
            for d in doc["program"]["definitions"]:
                S = list(doc["program"]["definitions"][d]["sites"]); r.shuffle(S)
                for a, b in list(zip(S[::2], S[1::2]))[:6]:
                    x, y = r.choice(PAIRS); have = doc["program"]["definitions"][d]["sites"]
                    if x not in have and y not in have: rename(doc, a, x, d); rename(doc, b, y, d)
        n = 0 if m < 4 else r.choice([1, 1, 2, 2, 3])
    else:
        doc = copy.deepcopy(r.choice(starts)); n = r.choice([0, 1, 1, 2, 3])
        if r.random() < .3 and isinstance(doc.get("grant"), dict): doc["grant"] = dict(W=r.randint(0, 30), C=r.randint(0, 9))
    after = []
    for _ in range(n):
        try: g = fault(r, doc); after += [g] if g else []
        except (KeyError, IndexError, TypeError, AttributeError): pass       # an earlier fault took the place away
    t = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    for g in after: t = g(t)
    return t.encode()
