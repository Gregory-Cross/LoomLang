"""Written corners: equal names, equal hashes, equal spellings, two faults in both orders, places used twice. Prints the base's answer and who differs.
usage: corners.py REPO IMAGE...        corners.documents() -> {name: document}"""
import copy, itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import compare, draw
X, Y = draw.PAIRS[0]          # equal Hashtbl.hash
def doc(defs, pool=None, declarations=(("ch", 3), ("a", 2)), grant=(1000, 100), stop="no-external-interruption", offered=("h",), selection=("d", "entry", 1)):
    p = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "k0": 0, "k1": 1, "c0": ["case", "ch", 3, 0, "k1"], "c2": ["case", "ch", 3, 2, "k0"], **(pool or {})}
    return dict(batch="REV", start="C", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop, scope="serial-root"),
        pool=p, admissions={"h": "c2"}, offered=list(offered), grant=dict(W=grant[0], C=grant[1]), declarations=[list(x) for x in declarations], program=dict(entry="d", definitions=defs), selection=list(selection), builtin_pool=["e", "none"])
def D(root, sites, ps=("p",)): return dict(parameters=list(ps), root=root, sites=sites)
def documents():
    L = lambda k="k1": ["literal", k]; o = {}
    call = lambda t, n=1: D("r", {"r": ["call", t, ["a%d" % j for j in range(n)]], **{"a%d" % j: L() for j in range(n)}})
    o["hash-unknown-definition"] = doc({"d": call(Y), X: D("r", {"r": ["local", X + ".p"]})})
    o["hash-two-definitions"] = doc({"d": call(Y), X: D("r", {"r": L("k0")}), Y: D("r", {"r": ["local", Y + ".p"]})})
    o["hash-two-sites"] = doc({"d": D("r", {"r": ["prim", "sub", [X, Y]], X: L("k1"), Y: L("k0")})})
    o["hash-unknown-site"] = doc({"d": D("r", {"r": ["length", Y], X: L("k1")})})
    o["hash-unreachable-site"] = doc({"d": D(X, {X: L("k1"), Y: L("k0")})})
    o["hash-parameters"] = doc({"d": call("f", 2), "f": D("r", {"r": ["prim", "sub", ["x", "y"]], "x": ["local", "f." + X], "y": ["local", "f." + Y]}, (X, Y))})
    o["hash-pool-and-choices"] = doc({"d": D("r", {"r": ["tuple", ["x", "y"]], "x": L(X), "y": L(Y)})}, {X: 7, Y: 9}, ((X, 2), (Y, 3), ("ch", 3)))
    o["hash-local"] = doc({"d": D("r", {"r": ["local", "d." + Y]}, (X,))})
    for n, w in (("9", "abcdefgh"), ("300", "w" * 299)): o["names-alike-to-byte-" + n] = doc({"d": D("r", {"r": ["prim", "sub", [w + "1", w + "2"]], w + "1": L("k1"), w + "2": L("k0")})})
    for ps in ("pp", "pqp", "pqpq", "pqqp"): o["repeated-parameters-" + ps] = doc({"d": call("f", len(ps)), "f": D("r", {"r": L()}, ps)})
    for c in ("aba", "abab", "abba"): o["repeated-choices-" + c] = doc({"d": D("r", {"r": L()})}, declarations=[("ch", 3)] + [(x, 2) for x in c])
    for h in ("hh", "hgh"): o["offered-" + h] = doc({"d": D("r", {"r": L()})}, offered=h)
    # a rule's variable b0 and branch 0 of an analysis at r0 have one spelling: f.r0.b0
    def spelled(used): return {"d": call("f"), "f": dict(parameters=["q"], rules=[dict(patterns=[["var", "b0"]], body="r0")], sites={"r0": ["case_of", "s", "option", [[0, "x"], [1, "y"]], None], "s": L("none"), "x": ["local", "f.r0.b0"] if used else L(), "y": L("k0")})}
    o["one-spelling-two-binders"] = doc(spelled(True)); o["one-spelling-unused"] = doc(spelled(False))
    o["variables-of-a-head-equal"] = doc({"d": call("f", 2), "f": dict(parameters=["q", "s"], rules=[dict(patterns=[["var", "x"], ["var", "x"]], body="u")], sites={"u": ["local", "f.r0.x"]})})
    o["scope-ends"] = doc({"d": D("r", {"r": ["tuple", ["l", "m"]], "l": ["let", "i", "b"], "i": L(), "b": ["local", "d.l"], "m": ["local", "d.l"]})})
    o["scope-ends-before-the-next-let"] = doc({"d": D("r", {"r": ["tuple", ["l", "m"]], "l": ["let", "i", "b"], "i": L(), "b": ["local", "d.l"], "m": ["let", "j", "c"], "j": L(), "c": ["local", "d.l"]})})
    o["own-initializer"] = doc({"d": D("l", {"l": ["let", "i", "b"], "i": ["local", "d.l"], "b": L()})})
    o["let-in-let"] = doc({"d": D("l", {"l": ["let", "i", "m"], "i": L(), "m": ["let", "j", "b"], "j": ["local", "d.l"], "b": ["prim", "add", ["x", "y"]], "x": ["local", "d.l"], "y": ["local", "d.m"]})})
    for n, bs in {"01010": [0, 1, 0, 1, 0], "000": [0, 0, 0], "030": [0, 3, 0], "3300": [3, 3, 0, 0], "201": [2, 0, 1], "20": [2, 0], "022": [0, 2, 2], "big": [2**70, 0, 2**70, 2**64]}.items():
        for c in ("ch", "undeclared", "option"):
            for other in (None, "w"): o["branches-%s-%s%s" % (n, c, "-default" if other else "")] = doc({"d": D("r", {"r": ["case_of", "s", c, [[a, "b%d" % j] for j, a in enumerate(bs)], other], "s": ["local", "d.p"], **{"b%d" % j: L("k%d" % (j % 2)) for j in range(len(bs))}, **({"w": L()} if other else {})})})
    # two or three faults: every order of the places they stand in, and spread over two definitions
    bad = {"site": ("length", "gone"), "definition": ("call", "gone", []), "local": ("local", "d.gone"), "literal": ("literal", "gone"), "arity": ("call", "g", []), "own": ("length", "r")}
    for (a, x), (b, y) in itertools.permutations(bad.items(), 2):
        g = D("r", {"r": L()})
        o["two-faults-%s-%s" % (a, b)] = doc({"d": D("r", {"r": ["tuple", ["m", "n"]], "m": list(x), "n": list(y)}), "g": g})
        o["two-faults-written-%s-%s" % (a, b)] = doc({"d": D("r", {"n": list(y), "m": list(x), "r": ["tuple", ["m", "n"]]}), "g": g})
        fix = lambda z: [w.replace("d.gone", "f.gone") if isinstance(w, str) else w for w in z]
        o["two-faults-apart-%s-%s" % (a, b)] = doc({"d": D("m", {"m": list(x)}), "f": D("r", {"r": ["tuple", ["n"]], "n": fix(y)}), "g": g})
        o["two-faults-and-parameters-%s-%s" % (a, b)] = doc({"f": D("r", {"r": ["tuple", ["n"]], "n": fix(y)}, "pp"), "d": D("m", {"m": list(x)}), "g": g}, declarations=[("a", 2), ("a", 2)])
    o["used-twice"] = doc({"d": D("r", {"r": ["tuple", ["m", "m"]], "m": L()})}); o["primitive-twice"] = doc({"d": D("r", {"r": ["prim", "add", ["m", "m"]], "m": L()})})
    o["cycle"] = doc({"d": D("r", {"r": ["length", "m"], "m": ["length", "r"]})})
    for t in (("nowhere", "r", 1), ("d", "nowhere", 1), ("d", "l", 1), ("d", "r", 0), ("f", "r", 1), ("d", "entry", 1)):
        for after in ("before-quote", "hold", "commit"):
            o["planned-%s-%s-%d-%s" % (*t, after)] = doc({"d": D("r", {"r": ["length", "l"], "l": ["let", "i", "b"], "i": L(), "b": ["tuple", []]}), "f": D("r", {"r": L()})}, stop=dict(selection=list(t), after=after, cause="why"), selection=t if t[2] else ("d", "r", 1))
    for w, c in itertools.product(range(0, 7), range(0, 3)): o["grant-%d-%d" % (w, c)] = doc(spelled(False), grant=(w, c))
    return o
def shared(repo):
    """profile b8: one written place under two binders, in a cycle, and beside an unreached one"""
    base = next(s for s in draw.committed(repo) if s["batch"] == "B8" and s["start"] == "G01"); o = {}
    v, w = "v1", "v2"
    for n, S in {"same-place-one-binder": {"n0": ["let", "n1", "n2"], "n1": ["literal", v], "n2": ["prim", "divmod", ["n3", "n3"]], "n3": ["local", "d0.n0"]},
                 "same-place-two-scopes": {"n0": ["prim", "divmod", ["n1", "n4"]], "n1": ["let", "n2", "n3"], "n2": ["literal", v], "n3": ["local", "d0.p0"], "n4": ["let", "n5", "n3"], "n5": ["literal", w]},
                 "same-place-out-of-scope": {"n0": ["prim", "divmod", ["n1", "n3"]], "n1": ["let", "n2", "n3"], "n2": ["literal", v], "n3": ["local", "d0.n1"]},
                 "cycle": {"n0": ["prim", "divmod", ["n1", "n1"]], "n1": ["prim", "divmod", ["n0", "n1"]]}, "unreached": {"n0": ["local", "d0.p0"], "n7": ["literal", v]}, "unreached-first": {"n7": ["literal", v], "n8": ["local", "d0.gone"], "n0": ["local", "d0.p0"]},
                 "shared-let": {"n0": ["prim", "divmod", ["n1", "n1"]], "n1": ["let", "n2", "n3"], "n2": ["literal", w], "n3": ["local", "d0.n1"]}}.items():
        d = copy.deepcopy(base); d["program"]["definitions"]["d0"]["sites"] = S; o["b8-" + n] = d
    return o
if __name__ == "__main__":
    bad = {}; answers = {}
    alldocs = {**documents(), **shared(sys.argv[1])}
    for n, d in alldocs.items():
        b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
        for o in ("ordinary", "linked-exact"):
            g = [compare.run(im, b, o) for im in sys.argv[2:]]
            answers[n] = compare.kind(g[0]) if not g[0][0] else "refused " + g[0][2].decode().strip().splitlines()[-1][-110:]
            for im, x in zip(sys.argv[2:], g):
                if x != g[0]: bad.setdefault(Path(im).name, []).append(n + "/" + o)
    print(len(alldocs), "documents, both observers;", len(set(answers.values())), "different answers; refused:", sum(a.startswith("refused") for a in answers.values()))
    for im in sys.argv[2:]: x = bad.get(Path(im).name, []); print(Path(im).name, "differs from the first in", len(x), "runs", x[:4])
    if len(sys.argv) == 4:
        for n, a in answers.items(): print("  ", n, "|", a)
