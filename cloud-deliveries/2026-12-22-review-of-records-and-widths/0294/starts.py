"""E3 starts for the census: every start of edition 3 in the repository, the author's twelve, and mine.

usage: python3 -B starts.py REPOSITORY [AUTHOR_FOLDER]      prints the counts
Importable: load(repo, author) -> list of (label, document); mine() -> only my own starts."""
import copy, json, pathlib, sys
E, N = ["tuple", []], ["case", "option", 2, 0, "e"]
def doc(name, sites, root="r", more=None, pool=None, inp="x", W=400, C=100, choices=(("c", 2),), selection=None, schedule="no-external-interruption", profile="a3b-pair", builtin=(), entry="d"):
    pool = pool or {"z": 0, "one": 1, "x": 2, "three": 3}
    return {"batch": "R", "start": name, "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
        "export": "b", "program": "P-" + name, "schedule": schedule, "scope": "serial-root"}, "pool": pool, "admissions": {"in": inp}, "offered": ["in"], "grant": {"W": W, "C": C},
        "declarations": [list(c) for c in choices], "program": {"entry": entry, "definitions": {entry: {"parameters": ["p"], "sites": sites, "root": root}, **(more or {})}},
        "selection": selection or [entry, "entry", 1], "builtin_pool": list(builtin)}
def ruled(sites, *rules): return {"parameters": ["q"], "sites": sites, "rules": [{"patterns": p, "body": b} for p, b in rules]}
OPS = {   # one start per operation; r is the operation, its operands are paid reads
    "tuple": ["tuple", ["a", "b"]], "case": ["case", "c", 1, "a"], "add": ["prim", "add", ["a", "b"]], "sub": ["prim", "sub", ["b", "a"]], "compare": ["prim", "compare", ["a", "b"]],
    "wadd": ["prim", "add", ["t", "b"]], "wsub": ["prim", "sub", ["b", "k"]], "wcompare": ["prim", "compare", ["k", "t"]], "get": ["get", "t", "a"], "getout": ["get", "t", "b"], "getwrong": ["get", "b", "k"],
    "length": ["length", "t"], "lengthwrong": ["length", "k"], "call": ["call", "g", ["a", "b"]], "ruled": ["call", "f", ["k"]]}
READS = {"a": ["literal", "one"], "b": ["literal", "x"], "t": ["literal", "t"], "k": ["literal", "k"]}
POOL = {"z": 0, "one": 1, "x": 2, "t": ["tuple", ["one", "x"]], "k": ["case", "c", 2, 0, "x"]}
G = {"parameters": ["u", "v"], "sites": {"w": ["local", "g.v"]}, "root": "w"}
F = ruled({"w": ["local", "f.r0.y"]}, ([["con", "c", 0, [["var", "y"]]]], "w"))
def op(kind, name, **kw):
    node = OPS[kind]; names = [x for x in json.dumps(node).replace('"', " ").replace("[", " ").replace("]", " ").replace(",", " ").split() if x in READS]
    sites = {"r": node, **{n: READS[n] for n in names}}
    return doc(name, sites, more={k: v for k, v in (("g", G), ("f", F)) if k in json.dumps(node)}, pool=POOL, **kw)
def mine():
    out = []
    for k in OPS:                       # paid, three hook stages, refusals by W and by C
        out.append(op(k, k + "-paid", selection=["d", "r", 1]))
        for after in ("before-quote", "hold", "commit"): out.append(op(k, f"{k}-{after}", schedule={"selection": ["d", "r", 1], "after": after, "cause": "timer"}, selection=["d", "r", 1]))
        out += [op(k, k + "-W", W=3), op(k, k + "-W2", W=4, C=0), op(k, k + "-C", C=0), op(k, k + "-C1", C=1)]
    for after in ("before-quote", "hold", "commit"):
        out.append(doc("entry-" + after, {"r": ["local", "d.p"]}, schedule={"selection": ["d", "entry", 1], "after": after, "cause": "timer"}))
        out.append(doc("nest-" + after, {"r": ["tuple", ["l1", "s"]], "l1": ["literal", "one"], "s": ["prim", "add", ["l2", "u"]], "l2": ["literal", "x"], "u": ["call", "g", ["l3", "h"]], "l3": ["literal", "x"], "h": ["length", "m"], "m": ["literal", "x"]},
                       more={"g": G}, schedule={"selection": ["d", "m", 1], "after": after, "cause": "timer"}))
        out.append(doc("cut2-" + after, {"r": ["case_of", "i", "c", [], "o"], "i": ["case_of", "x", "c", [[1, "o1"]], "o2"], "x": ["local", "d.p"], "o": ["literal", "x"], "o1": ["literal", "x"], "o2": ["literal", "x"]}, schedule={"selection": ["d", "x", 1], "after": after, "cause": "timer"}))
    none = {"n": ["case_of", "ns", "c", [], "nx"], "ns": ["literal", "x"], "nx": ["literal", "x"]}       # a bare none
    out += [doc("none-fields", {"r": ["tuple", ["n", "o", "l"]], **none, "o": ["case", "option", 1, "n2"], "n2": ["case_of", "ns2", "c", [], "nx2"], "ns2": ["literal", "x"], "nx2": ["literal", "x"], "l": ["let", "i", "lr"], "i": ["case_of", "is", "c", [], "ix"], "is": ["literal", "x"], "ix": ["literal", "x"], "lr": ["local", "d.l"]}),
            doc("none-return", {"r": none["n"], "ns": none["ns"], "nx": none["nx"]}), doc("none-subject", {"r": ["case_of", "n", "option", [[0, "y"], [1, "w"]], None], **none, "y": ["local", "d.r.b0"], "w": ["local", "d.r.b1"]}),
            doc("none-head", {"r": ["call", "h", ["n", "v"]], **none, "v": ["literal", "x"]}, more={"h": {"parameters": ["u", "v"], "sites": {"b": ["local", "h.r1.x"], "e": ["literal", "x"]}, "rules": [{"patterns": [["con", "option", 1, []], ["var", "y"]], "body": "e"}, {"patterns": [["var", "x"], ["var", "y"]], "body": "b"}]}}),
            doc("none-pending", {"r": ["call", "g", ["n", "s"]], **none, "s": ["tuple", ["v"]], "v": ["literal", "x"]}, more={"g": G}), doc("none-pending-W", {"r": ["call", "g", ["n", "s"]], **none, "s": ["tuple", ["v"]], "v": ["literal", "x"]}, more={"g": G}, W=4)]
    P = {"z": 0, "x": 2, "e": E, "k0": ["case", "c", 2, 0, "e"], "k1": ["case", "c", 2, 1, "x"], "kk": ["case", "c", 2, 0, "k1"], "t": ["tuple", ["x", "e"]]}
    body = {"b0": ["literal", "x"], "b1": ["literal", "x"], "b2": ["local", "h.r2.y"]}
    rules = ([["con", "c", 0, []]], "b0"), ([["con", "c", 1, [["con", "c", 0, []]]]], "b1"), ([["con", "c", 0, [["con", "c", 1, [["var", "y"]]]]]], "b2")
    for v in ("k0", "k1", "kk", "t", "x"): out.append(doc("head-" + v, {"r": ["call", "h", ["a"]], "a": ["literal", v]}, more={"h": ruled(body, *rules)}, pool=P, selection=["d", "r", 1]))
    two = {"parameters": ["u", "v"], "sites": {"b": ["local", "h.r0.y"]}, "rules": [{"patterns": [["var", "y"], ["con", "c", 1, [["var", "w"]]]], "body": "b"}]}
    out += [doc("fail-two", {"r": ["tuple", ["c"]], "c": ["call", "h", ["a", "b"]], "a": ["literal", "t"], "b": ["literal", "kk"]}, more={"h": two}, pool=P, selection=["d", "c", 1])]
    out += [doc("nozero", {"r": ["tuple", ["s", "s2", "q"]], "s": ["prim", "sub", ["a", "b"]], "s2": ["prim", "sub", ["a2", "b2"]], "a": ["local", "d.p"], "b": ["literal", "x"], "a2": ["local", "d.p"], "b2": ["literal", "x"], "q": ["length", "e"], "e": ["tuple", []]}, pool={"x": 2}, profile="a3a-pair", choices=()),
            doc("norules", {"r": ["local", "d.p"]}, W=2, C=0), doc("deep", {"r": ["tuple", ["m", "m2"]], "m": ["literal", "t"], "m2": ["literal", "kk"]}, pool=P, inp="t")]
    wide = {"a": ["literal", "w5"], "b": ["literal", "w5b"], "c": ["literal", "one"], "s": ["literal", "w4"]}; Q = {"w5": 21, "w5b": 17, "w4": 9, "one": 1}
    for op_, l, r in (("sub", "a", "c"), ("sub", "a", "s"), ("sub", "a", "b"), ("sub", "s", "a"), ("add", "a", "b"), ("add", "a", "c"), ("compare", "a", "b"), ("compare", "b", "a"), ("compare", "a", "c"), ("sub", "a", "b2")):
        w = dict(wide, b2=["literal", "w5"])
        for W, C in ((3, 0), (3, 4), (3, 100), (400, 100), (400, 0)): out.append(doc(f"w-{op_}-{l}{r}-{W}-{C}", {"r": ["prim", op_, [l, r]], l: w[l], r: w[r]}, pool=Q, inp="w5", W=W, C=C, profile="a3a-pair", choices=()))
    return out
def find(x, use):
    if isinstance(x, dict) and "context" in x and "program" in x: use(x)
    elif isinstance(x, (dict, list)):
        for y in x.values() if isinstance(x, dict) else x: find(y, use)
def load(repo, author=None):
    repo = pathlib.Path(repo); out = []
    def add(label, d):
        if isinstance(d, dict) and "context" in d and d["context"].get("descriptors", {}).get("profile") in ("a3a-pair", "a3b-pair"): out.append((label, d))
    e3 = repo / "compiler/m2/editions/E3"
    for f in sorted(e3.glob("*/*.json")) + sorted((repo / "compiler/m2/development").glob("*.json")) + [repo / "reference/ocaml/a3b-program-starts.json"]:
        find(json.loads(f.read_bytes().decode()), lambda d: add(str(f.relative_to(repo)), d))
    b = json.loads((e3 / "byte-cases.json").read_bytes().decode())
    for t in b["reports"] + b["interruptions"]: add("byte-cases", t["offer"])
    if author:
        for l in (pathlib.Path(author) / "DOCUMENTS.jsonl").read_text(encoding="utf-8").splitlines(): add("author", json.loads(l))
    return out + [("mine", d) for d in mine()]
if __name__ == "__main__":
    import collections
    print(collections.Counter(l.rsplit("/", 1)[0] for l, _ in load(*sys.argv[1:])))
