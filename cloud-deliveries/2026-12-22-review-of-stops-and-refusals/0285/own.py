"""My own documents: the nine causes alone on a3b-pair, each with its a3a-pair twin (2 grounds) and its mended twin, and the refusal
texts of the evaluator that no document of 0285 reaches. python3 -B own.py REF OUT.jsonl [plant]
A row: name, profile, observer, document (text), want. want: ["document", text], ["report", record's report], ["count", n], ["screen"], ["run", result, paid]"""
import copy, json, sys
from common import *
ROWS = []
def doc(profile="a3a-pair", declare=None, pool=None, grant=None, **definitions):
    return dict(batch="B", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b", program="P",
                schedule="no-external-interruption", scope="serial-root"), pool=pool or dict(n=1), admissions=dict(h="n"), offered=["h"], grant=grant or dict(W=99, C=9), declarations=declare or {},
                program=dict(entry="d", definitions=dict(dict(d=fn("x", x=P)), **definitions)), selection=["d", "entry", 1], builtin_pool=[])
P = ["local", "d.p"]
def fn(root, **sites): return dict(parameters=["p"], sites=sites, root=root)
def rule(patterns, body="x", parameters=("q",), **sites): return dict(parameters=list(parameters), sites=sites or dict(x=["literal", "n"]), rules=[dict(patterns=patterns, body=body)])
def raw(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":"))
def add(name, d, *want, observer="linked-exact"): ROWS.append(dict(name=name, observer=observer, document=d if isinstance(d, str) else raw(d), want=list(want)))
def edit(d, *path, to=KeyError):
    d = copy.deepcopy(d); at = d
    for k in path[:-1]: at = at[k]
    if to is KeyError: del at[path[-1]]
    else: at[path[-1]] = to
    return d
def rep(category, cause, locus, **extras): return dict(category=category, cause=cause, detail=cause, phase="pre-entry", subject=dict(kind="program", program="P"), locus=locus, **extras)
# 1. The nine. Smallest by number of written sites, patterns and arms: the entry is the analysis itself, or one unused definition of one site.
site = dict(kind="occurrence", definition="d", occurrence="x"); head = dict(kind="rule-head", definition="f", rule=0); deep = dict(head, parameter_position=1, payload_depth=0)
cases = lambda choice, arms, other=None, **s: dict(d=fn("x", x=["case_of", "s", choice, arms, other], s=P, **s))
T = ["tuple", []]
NINE = [
 ("undeclared-analysis-choice", cases("z", []), cases("option", [], "y", y=P), site, dict(choice="z")),
 ("duplicate-branch-number", cases("a", [[0, "y"], [0, "w"]], y=P, w=P), cases("a", [[0, "y"]], y=P), site, dict(choice="a", position=1, alternative=0, count=1)),
 ("branch-number-out-of-range", cases("e", [[0, "y"]], y=P), cases("e", []), site, dict(choice="e", position=0, alternative=0, count=0)),
 ("incomplete-case-coverage", cases("a", []), cases("a", [[0, "y"]], y=P), site, {}),
 ("empty-rule-definition", dict(f=dict(parameters=["q"], sites={}, rules=[])), dict(f=rule([["var", "x"]])), dict(kind="definition", definition="f"), {}),
 ("rule-head-arity", dict(f=rule([])), dict(f=rule([["var", "x"]])), head, dict(expected=1, observed=0)),
 ("duplicate-pattern-variable", dict(f=rule([["var", "x"], ["var", "x"]], parameters=("q", "r"))), dict(f=rule([["var", "x"], ["var", "y"]], parameters=("q", "r"))), dict(deep, parameter_position=2), dict(variable="x")),
 ("undeclared-pattern-choice", dict(f=rule([["con", "z", 0, []]])), dict(f=rule([["con", "a", 0, []]])), deep, dict(choice="z")),
 ("pattern-alternative-out-of-range", dict(f=rule([["con", "a", 1, []]])), dict(f=rule([["con", "a", 0, []]])), deep, dict(choice="a", alternative=1, count=1))]
if "locus" in sys.argv[3:]: NINE[6] = (*NINE[6][:3], dict(deep, parameter_position=1), NINE[6][4])
for cause, bad, good, locus, extras in NINE:
    dec = dict(a=1, e=0); b = lambda p, x: doc(p, dec, **x)
    for o in BOTH: add("nine/" + cause + "/a3b", b("a3b-pair", bad), "report", rep("admission", cause, locus, **extras), observer=o)
    add("nine/" + cause + "/a3a", b("a3a-pair", bad), "count", 2)
    if "d" in good: value = "option.0(⟨⟩)" if cause != "undeclared-analysis-choice" else "option.0(⟨⟩)"
    # The input is the natural 1, so an analysis yields a structural none for (2,0). With the rule unused, the entry returns 1 for (2,0).
    add("nine/" + cause + "/a3b mended", b("a3b-pair", good), "run", "option.0(⟨⟩)" if "d" in good else 1, [2, 0])
    row = (dict(kind="definition", definition="f"), "rule-selection") if "f" in good else (site, "analysis")
    add("nine/" + cause + "/a3a mended", b("a3a-pair", good), "report", rep("profile", "missing-operation-row", row[0], operation=row[1], profile="a3a-pair"))
# 2. The four document errors of 0285 that lie in a rule or an analysis: mend the fault alone, and just the missing row is left.
A = doc(d=fn("x", x=["case_of", "s", "option", [[0, "y"]], "z"], s=P, y=P, z=P)); RS = rep("profile", "missing-operation-row", dict(kind="definition", definition="f"), operation="rule-selection", profile="a3a-pair")
for n, d, w in (("analysis-subject-binder", A, rep("profile", "missing-operation-row", site, operation="analysis", profile="a3a-pair")), ("too-many-pattern-children", doc(f=rule([["con", "option", 0, [["var", "u"]]]])), RS),
                ("pattern-name-dot", doc(f=rule([["var", "a"]])), RS), ("ruled-parameter-hidden", doc(f=rule([["var", "q"]], x=["local", "f.r0.q"])), RS)): add("tight/" + n, d, "report", w)
# 3. Refusal texts that nothing in 0285 reaches.
D, t = doc(), raw(doc())
for n, x, w in (("unterminated string", t[:-1] + '"', "expected ',' or '}'"), ("text cut in a string", t[:10], "unterminated string"), ("member without colon", t.replace('"batch":', '"batch" ', 1), "expected ':'"),
 ("trailing comma", t[:-1] + ",}", "expected '\"'"), ("array without comma", t.replace('["d","entry",1]', '["d" "entry",1]'), "expected ',' or ']'"), ("half a null", t.replace('"n":1', '"n":nul'), "expected null"),
 ("null for a value", t.replace('"n":1', '"n":null'), "unknown pool entry form"), ("65 open containers", "[" * 65, "nesting bound"), ("byte order mark", "\ufeff" + t, "unexpected byte")): add("text/" + n, x, "document", w)
X = ("program", "definitions", "d", "sites", "x")
two = doc(d=fn("x", x=["tuple", ["y", "z"]], y=["prim", "add", ["u", "u"]], z=["local", "d.p"], u=P)); F1 = doc(f=dict(parameters=["q"], sites=dict(t=["local", "f.q"]), root="t"))
S = lambda *t, after="commit": dict(selection=list(t), after=after, cause="c")
LET = doc(d=fn("x", x=["let", "i", "b"], i=P, b=["local", "d.x"])); at = ("context", "schedule")
for n, d, w in (("context an array", edit(D, "context", to=[]), "expected an object at /context"), ("no start", edit(D, "start"), "missing member start"), ("empty site", edit(D, *X, to=[]), "at /program/definitions/d/sites/x/0"),
 ("a pattern of another word", doc(f=rule([["any", "x"]])), "unknown pattern form"), ("else a number", doc(d=fn("x", x=["case_of", "s", "option", [], 1], s=P)), "sites/x/4"),
 ("a pool entry of another word", edit(D, "pool", "n", to=["list", []]), "unknown pool entry form"), ("a member more in a rule", edit(doc(f=rule([["var", "x"]])), "program", "definitions", "f", "rules", 0, "z", to=0), "unknown member z"),
 ("a rule without a body", edit(doc(f=rule([["var", "x"]])), "program", "definitions", "f", "rules", 0, "body"), "missing member body"),
 ("two equal tuples in the pool", edit(D, "pool", to=dict(n=1, a=T, b=T)), "two pool references hold one value"), ("a cycle through a case", edit(D, "pool", to=dict(n=1, c=["case", "option", 2, 0, "c"])), "holds itself at /pool/c/4"),
 ("no definitions", edit(D, "program", "definitions", to={}), "no definition"), ("the entry by rules", doc(d=dict(rule([["var", "x"]]), parameters=["p"])), "not one by rules"),
 ("one handle offered twice", edit(D, "offered", to=["h", "h"]), "offered twice"), ("two handles offered", edit(edit(D, "admissions", to=dict(h="n", g="n")), "offered", to=["h", "g"]), "one offered handle only"),
 ("an entry with two parameters", edit(D, "program", "definitions", "d", "parameters", to=["p", "q"]), "unary entry"), ("a call to a definition without parameters", doc(d=fn("x", x=["call", "f", []]), f=dict(parameters=[], sites=dict(t=T), root="t")), "nullary call"),
 ("two binders with one spelling", doc(f=rule([["var", "b0"]], "r0", r0=["case_of", "u", "option", [[0, "w"]], "x"], u=T, w=["local", "f.r0.b0"], x=T)), "written name of two binders"),
 ("one site in two rules", doc(f=dict(parameters=["q"], sites=dict(x=T), rules=[dict(patterns=[["var", "a"]], body="x"), dict(patterns=[["var", "b"]], body="x")])), "two parents"),
 ("both parts of a get are one site", doc(d=fn("x", x=["get", "y", "y"], y=P)), "two parents"), ("a shared operand used once more", edit(edit(two, *X, to=["tuple", ["y", "u"]]), "program", "definitions", "d", "sites", "z"), "two parents"),
 ("schedule a list", edit(D, *at, to=[]), "schedule string or intervention"), ("schedule another word", edit(D, *at, to="none"), "no external interruption only"), ("schedule at an unknown definition", edit(D, *at, to=S("z", "x", 1)), "unknown definition z"),
 ("schedule at another entry", edit(F1, *at, to=S("f", "entry", 1)), "no priced event at f.entry"), ("schedule with a member more", edit(D, *at, to=dict(S("d", "x", 1), z=0)), "unknown member z"), ("schedule without a cause", edit(D, *at, to=dict(selection=["d", "x", 1], after="hold")), "missing member cause"),
 *((f"a declared name with {m}", doc(declare={"a" + m: 1}), "mark of the printed form") for m in "(),⟨⟩"), ("a mark, and a missing grant", edit(doc(declare={"a(": 1}), "grant", to={}), "mark of the printed form"),
 ("a declaration of three", doc(declare=[["a", 1, 1]]), "2 elements, found 3")): add("text/" + n, d, "document", w)
two_ok = doc(d=fn("x", x=["tuple", ["y"]], y=["prim", "add", ["u", "u"]], u=P))
add("near/a shared operand", two_ok, "run", "⟨2⟩", [31, 4])  # entry 1, two reads 2, the sum (24,2), a tuple of one with a field of width 2 (4,2)
add("near/a mark that only looks like one", doc(declare={"a〈,".replace(",", ""): 1}), "run", 1, [2, 0])
add("near/an undeclared name with a mark", doc(d=fn("x", x=["case", "a.b", 0, "y"], y=P)), "report", rep("admission", "undeclared-choice", dict(site, kind="constructor"), choice="a.b", alternative=0))
add("near/a helper without parameters that nothing calls", doc(f=dict(parameters=[], sites=dict(t=T), root="t")), "run", 1, [2, 0])
deepest = lambda n: [["con", "option", 1, deepest(n - 1)]] if n else [["var", "x"]]
add("near/64 open containers", doc(f=rule(deepest(28))), "report", RS)
add("text/65 open containers in a pattern", doc(f=rule(deepest(29))), "document", "nesting bound")
# 4. The screen after zero grounds: a3b-pair alone, five operand places, and through a let. One ground beside it wins.
an = dict(x=["case_of", "s", "option", [], "y"], s=P, y=P)
for n, form in (("add", ["prim", "add", ["x", "z"]]), ("sub", ["prim", "sub", ["z", "x"]]), ("compare", ["prim", "compare", ["x", "z"]]), ("get", ["get", "z", "x"]), ("length", ["length", "x"])):
    d = doc("a3b-pair", d=dict(fn("r", r=form, **an, **({} if n == "length" else dict(z=P))))); add("screen/" + n, d, "screen")
d = doc("a3b-pair", d=fn("r", r=["length", "l"], l=["let", "i", "x"], i=P, **an)); add("screen/through a let", d, "screen")
d = doc("a3b-pair", d=fn("r", r=["length", "x"], **an)); add("screen/and one ground", edit(d, "grant", to={}), "report", rep("configuration", "missing-required-grant", dict(kind="export", export="b")))
add("screen/on a3a it is one ground", edit(d, "context", "descriptors", "profile", to="a3a-pair"), "report", rep("profile", "missing-operation-row", site, operation="analysis", profile="a3a-pair"))
# 5. The three walk limits of A04, at 100000 and one more. Made here, not kept.
def wide(n, child="n"): return dict(n=1, z=0, bad=["case", "option", 3, 0, "z"], t=["tuple", [child] * n])
def roots(pool, offered="n", builtin=()): d = doc(pool=pool); d["admissions"]["h"] = offered; d["builtin_pool"] = list(builtin); return d
many = lambda n: dict({f"n{i}": i + 9 for i in range(n)}, n=1, t=["tuple", [f"n{i}" for i in range(n)]])
bound = "the walk of the admitted roots reached its bound of 100000 entries"
add("limit/100000 visits", roots(wide(99999), "t"), "run", None, [2, 0]); add("limit/100001 visits", roots(wide(100000), "t"), "document", bound)
add("limit/100000 reserved labels", roots(many(99999), builtin=["t"]), "run", 1, [2, 0]); add("limit/100001 reserved labels", roots(many(100000), builtin=["t"]), "document", bound)
add("limit/100000 reserved grounds", roots(wide(100000, "bad"), builtin=["t"]), "count", 100000); add("limit/100001 reserved grounds", roots(wide(100001, "bad"), builtin=["t"]), "document", bound)
if __name__ == "__main__":
    from collections import Counter
    kinds, bad = Counter(), []
    for r in ROWS:
        got = answer(*evaluator(sys.argv[1], r["document"].encode(), r["observer"])); w = r["want"]; group = r["name"].split("/")[0]
        ok = got[0] == w[0] and (w[0] == "screen" or w[0] == "document" and w[1] in got[1] or w[0] == "count" and got[1] == w[1] or w[0] == "report" and got[1]["report"] == w[1]
             or w[0] == "run" and (w[1] is None or got[1]["result"] == w[1]) and got[1]["paid"] == w[2])
        kinds[group, got[0]] += 1
        if not ok: bad.append((r["name"], r["observer"], "want", w, "got", got))
        r["got"] = got[1] if got[0] in ("document", "count", "screen") else got[0]
    for k, n in sorted(kinds.items()): print(*k, n)
    print("not as expected:", len(bad)); [print("  ", *(str(x)[:400] for x in b)) for b in bad]
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        for r in ROWS:
            if not r["name"].startswith("limit/"): f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
