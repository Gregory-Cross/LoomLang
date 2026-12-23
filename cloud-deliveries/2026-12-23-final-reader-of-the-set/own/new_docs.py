"""Writes the documents that the final reader proposes: each for a mistake that no document of the set noticed (plants.txt, mutants.txt)."""
import json, copy
from pathlib import Path
OUT = Path(__file__).resolve().parent / "docs"
def start(name, pool={"n": 1}, sites={"x": ["local", "d.p"]}, root="x", input="n", more={}, grant=(99, 99), decl=[], sel=("d", "entry", 1), bp=(), profile="a3b-pair"):
    pool, sites, more, decl = map(copy.deepcopy, (pool, sites, more, decl))
    return {"batch": "freeze", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
            "pool": pool, "admissions": {"h": input}, "offered": ["h"], "grant": {"W": grant[0], "C": grant[1]}, "declarations": decl, "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "sites": sites, "root": root}, **more}}, "selection": list(sel), "builtin_pool": list(bp)}
D = {}
def put(name, **k): D[name] = start(name, **k)
def raw(name, old, new, **k):
    t = json.dumps(start(name, **k), ensure_ascii=False, separators=(",", ":")).encode(); assert t.count(old) == 1, name; D[name] = t.replace(old, new)
E, N = ["tuple", []], ["case", "option", 2, 0, "e"]
both = {"x": ["tuple", ["l", "c"]], "l": ["length", "a"], "a": ["local", "d.p"], "c": ["prim", "compare", ["b", "b"]], "b": ["local", "d.p"]}
put("constants-of-the-pool-that-no-root-reaches-are-not-reused", pool={"n": 1, "e": E, "none": N}, sites=both, sel=("d", "c", 1))
put("a-literal-in-an-uncalled-definition-roots-the-constants", pool={"n": 1, "e": E, "none": N}, sites=both, more={"g": {"parameters": ["q"], "sites": {"y": ["literal", "none"]}, "root": "y"}}, sel=("d", "c", 1))
put("a-none-holds-the-empty-tuple-that-a-field-of-the-input-roots", pool={"n": 1, "e": E, "none": N, "t": ["tuple", ["n", "e"]]}, input="t", sites={"x": ["tuple", ["l", "c"]], "l": ["get", "b", "z"], "b": ["local", "d.p"], "z": ["local", "d.p"], "c": ["prim", "compare", ["i", "i"]], "i": ["literal", "n"]}, sel=("d", "c", 1))
RULED = {"parameters": ["q"], "sites": {"y": ["literal", "n"]}, "rules": [{"patterns": [["var", "v"]], "body": "y"}]}
put("members-are-sorted-by-bytes-not-by-utf-16", decl=[["😀", 1], ["\ufffd", 1]], more={"😀": RULED, "\ufffd": RULED})
put("two-spellings-of-one-letter-are-two-names", decl=[["\u00e9", 1], ["e\u0301", 2]], sites={"x": ["case", "e\u0301", 1, "y"], "y": ["case", "\u00e9", 0, "z"], "z": ["local", "d.p"]}, sel=("d", "x", 1))
raw("reader-no-comma-before-a-bracket", b'"offered":["h"]', b'"offered":["h",]')
raw("reader-no-fraction", b'"W":99', b'"W":99.0')
raw("reader-no-exponent", b'"W":99', b'"W":9e1')
raw("reader-no-sign", b'"W":99', b'"W":-9')
raw("reader-no-mark-of-byte-order", b'{"batch"', b'\xef\xbb\xbf{"batch"')
raw("reader-no-other-white-space", b'"batch":', b'"batch":\x0c')
D["reader-the-document-ends-too-soon"] = json.dumps(start("reader-the-document-ends-too-soon"), separators=(",", ":")).encode()[:-1]
def kind(name, path, value):
    d = start(name); x = d
    for k in path[:-1]: x = x[k]
    x[path[-1]] = value; D[name] = d
kind("a-list-is-no-pool", ["pool"], [])
kind("a-list-is-no-map-of-definitions", ["program", "definitions"], [])
kind("a-string-is-no-list-of-parameters", ["program", "definitions", "d", "parameters"], "p")
kind("a-number-is-no-list-of-declarations", ["declarations"], 0)
kind("a-context-is-no-string", ["context"], "A")
kind("the-entry-is-a-definition", ["program", "entry"], "e")
# ---- a value of another form or kind (E3-a). A language that walks strings like lists, or compares 0 with "0", accepts some of them silently.
def other(name, f):
    d = start("form-" + name, decl=[["a", 2]]); f(d); D["form-" + name] = d
def sites(name, y, **more):          # in an uncalled definition, so that an evaluator that doesn't look goes on to a record
    def f(d): d["program"]["definitions"]["g"] = {"parameters": ["q"], "sites": {"y": y, "x": ["local", "g.q"], **more}, "root": "y"}
    other(name, f)
sites("a-node-is-no-string", "x"); sites("a-node-is-no-empty-list", []); sites("a-node-has-a-known-word", ["nat", "x"]); sites("a-node-begins-with-its-word", [1, "x"])
sites("a-literal-has-one-label", ["literal", "n", "n"]); sites("a-literal-is-no-list", ["literal", ["n"]]); sites("a-local-is-no-number", ["local", 1])
sites("the-fields-of-a-tuple-are-no-string", ["tuple", "x"]); sites("a-field-of-a-tuple-is-no-node", ["tuple", [["literal", "n"]]])
sites("the-arguments-of-a-call-are-no-string", ["call", "d", "x"]); sites("the-operands-of-a-prim-are-no-string", ["prim", "add", "xz"], z=["local", "g.q"])
sites("the-number-of-a-case-is-no-string", ["case", "a", "0", "x"]); sites("the-choice-of-a-case-is-no-number", ["case", 0, 0, "x"]); sites("a-let-has-a-body", ["let", "x"])
sites("an-analysis-writes-its-else", ["case_of", "x", "a", [[0, "z"], [1, "w"]]], z=["literal", "n"], w=["literal", "n"])
sites("the-number-of-a-branch-is-no-string", ["case_of", "x", "a", [["0", "z"]], "w"], z=["literal", "n"], w=["literal", "n"])
sites("a-branch-has-two-parts", ["case_of", "x", "a", [[0, "z", "z"]], "w"], z=["literal", "n"], w=["literal", "n"])
sites("the-branches-are-a-list", ["case_of", "x", "a", {}, "w"], w=["literal", "n"]); sites("the-index-of-get-is-a-site", ["get", "x", 0])
def head(name, q):
    def f(d): d["program"]["definitions"]["g"] = {"parameters": ["q"], "sites": {"y": ["literal", "n"]}, "rules": [{"patterns": [q], "body": "y"}]}
    other(name, f)
head("a-pattern-is-no-string", "v"); head("a-pattern-is-no-empty-list", []); head("a-variable-has-a-name", ["var"]); head("a-variable-has-one-name", ["var", "v", "w"]); head("a-pattern-has-a-known-word", ["any", "v"])
head("a-constructor-has-its-list", ["con", "a", 0]); head("the-number-of-a-constructor-is-no-string", ["con", "a", "0", []]); head("the-child-of-a-constructor-is-in-a-list", ["con", "a", 0, "v"]); head("the-choice-of-a-constructor-is-no-number", ["con", 0, 0, []])
def definition(name, **g): other(name, lambda d: d["program"]["definitions"].update(g=dict({"parameters": ["q"], "sites": {"y": ["literal", "n"]}, "root": "y"}, **g)))
definition("a-root-is-no-list", root=["y"]); definition("a-parameter-is-no-number", parameters=[1]); definition("sites-are-no-list", sites=[["literal", "n"]])
other("rules-are-no-object", lambda d: d["program"]["definitions"].update(g={"parameters": ["q"], "sites": {}, "rules": {}}))
other("patterns-are-no-string", lambda d: d["program"]["definitions"].update(g={"parameters": ["q"], "sites": {"y": ["literal", "n"]}, "rules": [{"patterns": "v", "body": "y"}]}))
other("the-body-of-a-rule-is-no-node", lambda d: d["program"]["definitions"].update(g={"parameters": ["q"], "sites": {}, "rules": [{"patterns": [["var", "v"]], "body": ["literal", "n"]}]}))
for name, v in dict([("a-declaration-has-a-count", [["a"]]), ("a-declaration-has-two-parts", [["a", 2, 2]]), ("a-declaration-is-no-string", ["ab"]), ("a-count-is-no-string", [["a", "2"]]), ("a-count-in-an-object-is-no-string", {"a": "2"}), ("a-declared-name-is-no-number", [[1, 2]])]).items():
    other(name, lambda d, v=v: d.update(declarations=v))
for name, v in dict([("a-pool-entry-is-no-string", "1"), ("a-pool-entry-is-not-null", None), ("a-binary-natural-has-digits", ["natural", 3]), ("binary-digits-are-no-number", ["natural", 1, 1]), ("a-pool-tuple-holds-no-string", ["tuple", "n"]), ("a-pool-case-has-a-payload", ["case", "a", 2, 0]), ("a-pool-case-has-its-count", ["case", "a", 0, "n"]), ("the-number-of-a-pool-case-is-no-string", ["case", "a", 2, "0", "n"]), ("a-pool-entry-has-a-known-word", ["pair", "n", "n"])]).items():
    other(name, lambda d, v=v: d["pool"].update(m=v))
other("the-offer-is-no-string", lambda d: d.update(offered="h")); other("an-offered-handle-is-no-number", lambda d: d.update(offered=[0])); other("a-grant-is-no-list", lambda d: d.update(grant=[])); other("a-reserved-label-is-no-number", lambda d: d.update(builtin_pool=[1]))
other("a-selected-visit-is-no-string", lambda d: d["selection"].__setitem__(2, "1")); other("a-selection-is-no-string", lambda d: d.update(selection="dx1")); other("a-mapped-label-is-no-number", lambda d: d["admissions"].update(k=1))
other("a-batch-is-not-null", lambda d: d.update(batch=None)); other("descriptors-are-no-string", lambda d: d["context"].update(descriptors="a3b-pair")); other("a-schedule-is-not-null", lambda d: d["context"].update(schedule=None))
T = lambda **m: lambda d: d["context"].update(schedule=dict({"selection": ["d", "x", 1], "after": "commit", "cause": "c"}, **m))
other("a-target-has-a-visit", T(selection=["d", "x"])); other("the-visit-of-a-target-is-no-string", T(selection=["d", "x", "1"])); other("a-cause-is-no-number", T(cause=1)); other("a-target-has-no-fourth-part", T(selection=["d", "x", 1, 1]))
# ---- the reader between the parts of an object, and inside a string that breaks off
raw("reader-a-colon-follows-a-name", b'"batch":', b'"batch",'); raw("reader-a-name-is-a-string", b'"W":99', b'W:99'); raw("reader-a-comma-stands-between-members", b'"W":99,', b'"W":99 ')
raw("reader-no-comma-before-a-brace", b'"C":99}', b'"C":99,}'); raw("reader-a-bracket-closes-a-list", b'"offered":["h"]', b'"offered":["h"}')
for n, cut in (("reader-a-string-ends-too-soon", b'"offe'), ("reader-a-name-ends-before-its-colon", b'"offered"'), ("reader-a-character-ends-too-soon", b'"\xe2\x82')):
    t = json.dumps(start(n), separators=(",", ":")).encode(); D[n] = t[:t.index(b'"offered"')] + cut
# ---- what only a later rule sees
put("an-analysis-in-an-operation-in-the-body-of-a-let", sites={"x": ["let", "i", "s"], "i": ["literal", "n"], "s": ["prim", "sub", ["l", "k"]], "l": ["local", "d.p"], "k": ["case_of", "m", "option", [], "o"], "m": ["local", "d.p"], "o": ["literal", "n"]})
put("an-analysis-in-an-operation-in-an-initializer", sites={"x": ["let", "s", "i"], "i": ["literal", "n"], "s": ["length", "k"], "k": ["case_of", "m", "option", [], "o"], "m": ["local", "d.p"], "o": ["literal", "n"]})
chain = {"n": 1, "b": ["case", "zz", 1, 0, "n"], **{"t%d" % i: ["tuple", ["t%d" % (i - 1)] * 2 if i > 1 else ["b", "b"]] for i in range(1, 17)}}
put("reserved-grounds-of-exactly-100000", pool=chain, bp=["t%d" % i for i in range(1, 17) if 100000 >> i & 1])
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.json"): f.unlink()
    for n, d in D.items():
        (OUT / (n + ".json")).write_bytes((d if type(d) is bytes else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()) + b"\n")
    print(len(D))
