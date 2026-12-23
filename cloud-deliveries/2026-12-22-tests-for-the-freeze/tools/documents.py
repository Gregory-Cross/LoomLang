"""The new documents, in a short notation, each with the sentences it is for and what the pages demand. python3 -B documents.py OUT_FOLDER
Notation of a definition "d(p)": "x; x=add l r; l=local p; r=lit n" - the root, then the sites. "f(p,q)": "a.0(x), y -> s | z, w -> t; s=..." has rules.
Sites: local B, lit L, call F x.., tuple x.., case CHOICE J x, of SUBJECT CHOICE J:x .. else y, let INIT BODY, add/sub/compare l r, length t, get t i.
A binder B is written without its definition: p, a let's site, s.b0, r0.x. `expect` is said by hand for a refusal; a run is predicted by model.py."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
DOCS, RAW = {}, {}
def pattern(s):
    s = s.strip(); m = re.fullmatch(r"([^.()]+)\.(\d+)\((.*)\)", s)
    return ["con", m[1], int(m[2]), [pattern(m[3])] if m[3].strip() else []] if m else ["var", s]
def site(d, t):
    k, *a = t.split()
    if k == "local": return ["local", d + "." + a[0]]
    if k == "lit": return ["literal", a[0]]
    if k == "call": return ["call", a[0], a[1:]]
    if k == "tuple": return ["tuple", a]
    if k == "case": return ["case", a[0], int(a[1]), a[2]]
    if k in ("add", "sub", "compare"): return ["prim", k, a]
    if k == "of":
        arms = [x.split(":") for x in a[2:] if ":" in x]; return ["case_of", a[0], a[1], [[int(j), b] for j, b in arms], a[-1] if "else" in a else None]
    return [k, *a]
def split(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and not depth: out.append(cur); cur = ""
        else: cur += ch
    return out + [cur]
def definition(head, body):
    d, ps = head[:-1].split("("); first, *sites = [x.strip() for x in body.split(";") if x.strip()]
    r = {"parameters": [p.strip() for p in ps.split(",") if p.strip()], "sites": {n.strip(): site(d, t) for n, t in (x.split("=", 1) for x in sites)}}
    if "->" in first: r["rules"] = [{"patterns": [pattern(p) for p in split(h)], "body": b.strip()} for h, b in (x.split("->") for x in first.split("|"))]
    else: r["root"] = first
    return d, r
def doc(name, tests, defs=None, pool=None, input=None, decl=(), W=99, C=99, sel=None, profile="a3b-pair", builtin=(), stop=None, expect=None, edit=None, observer=None, today=None):
    """expect: None (a run), "document error", "analysis as operand", "N grounds", or a report's members as a dict. today: what the evaluator of today says where the decision changes it."""
    assert name not in DOCS, name
    pool = {"n": 1} if pool is None else pool; defs = defs or {"d(p)": "x; x=local p"}
    program = {"entry": next(iter(defs)).split("(")[0], "definitions": dict(definition(h, b) for h, b in defs.items())}
    d = {"batch": "freeze", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
         "export": "b", "program": "P", "schedule": dict(selection=list(stop[0]), after=stop[1], cause="power-loss") if stop else "no-external-interruption", "scope": "serial-root"},
         "pool": pool, "admissions": {"h": input or next(iter(pool))}, "offered": ["h"], "grant": {"W": W, "C": C}, "declarations": [list(x) for x in decl],
         "program": program, "selection": list(sel or (program["entry"], "entry", 1)), "builtin_pool": list(builtin)}
    if edit: d = edit(d) or d
    DOCS[name] = dict(name=name, tests=tests.split(), expect=expect, today=today, observer=observer, raw=d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
def put(path, value):
    """An edit that sets a member, given by its path."""
    def go(d):
        x = d; *way, last = path
        for k in way: x = x[k]
        x[last] = value
    return go
def drop(*path):
    def go(d):
        x = d; *way, last = path
        for k in way: x = x[k]
        del x[last]
    return go
def replace(old, new):
    """An edit of the bytes."""
    def go(d):
        b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); assert b.count(old) == 1, (old, b.count(old)); return b.replace(old, new)
    return go
A2, A3, AB = [("a", 2)], [("a", 3)], [("a", 2), ("b", 2)]
E = "document error"
# ---- 1. Document errors: what the document may not hold (E3-a) ----
for m, v in dict(admission_mode="program-choice-roots", rule_mode="guard-free-first-match", guard_mode="supplied-membership", reading="r", fixture_key="F/x", statement={"text": "t", "accept": 1, "reject": 0}, result_maps={}).items():
    doc("no-member-" + m.replace("_", "-"), "L11.10 L11.19 L11.20" if m.endswith("mode") or m == "reading" else "L11.19 L11.20", edit=put([m], v), expect=E)
doc("no-loop", "L11.10", {"d(p)": "x; x=local p"}, edit=put(["program", "definitions", "d", "sites", "x"], ["for", "y", "z"]), expect=E)
doc("no-divmod", "L11.10", {"d(p)": "x; x=divmod l r; l=local p; r=local p"}, edit=put(["program", "definitions", "d", "sites", "x"], ["prim", "divmod", ["l", "r"]]), expect=E)
doc("no-guards-on-a-call", "L11.10", {"d(p)": "x; x=call f y; y=local p", "f(q)": "z; z=local q"}, edit=put(["program", "definitions", "d", "sites", "x"], ["call", "f", ["y"], {"0": None}]), expect=E)
doc("no-conditions-in-a-definition", "L11.10 L11.21", edit=put(["program", "definitions", "d", "conditions"], []), expect=E)
doc("no-call-without-arguments", "L11.10 L15.4", {"d(p)": "x; x=call f", "f()": "z; z=lit n"}, expect=E)
for where, path in {"document": ["extra"], "context": ["context", "extra"], "descriptors": ["context", "descriptors", "extra"], "grant": ["grant", "X"], "program": ["program", "extra"], "definition": ["program", "definitions", "d", "extra"]}.items():
    doc("no-other-member-in-the-" + where, "L11.21 L11.23", edit=put(path, 1), expect=E)
doc("no-other-member-in-a-rule", "L11.21 L11.23", {"d(p)": "x; x=local p", "f(q)": "y -> z; z=local r0.y"}, edit=put(["program", "definitions", "f", "rules", 0, "extra"], 1), expect=E)
for m in ("batch", "start"): doc("needs-" + m, "L11.7 L11.18", edit=drop(m), expect=E)
for m in ("admission", "admission_map", "build", "program", "schedule"): doc("needs-context-" + m.replace("_", "-"), "L11.14", edit=drop("context", m), expect=E)
doc("needs-builtin-pool", "L11.15", edit=drop("builtin_pool"), expect=E)
doc("builtin-pool-is-a-list", "L11.15", edit=put(["builtin_pool"], {"n": 1}), expect=E)
doc("builtin-pool-label-resolves", "L11.16", builtin=["absent"], expect=E)
doc("needs-selection-under-ordinary", "L11.13", edit=drop("selection"), expect=E)
doc("selection-has-three-parts", "L11.13", edit=put(["selection"], ["d", "x"]), expect=E)
doc("selection-visit-is-a-natural", "L11.13", edit=put(["selection"], ["d", "x", "1"]), expect=E)
doc("export-is-b", "L11.7", edit=put(["context", "export"], "c"), expect=E)
doc("scope-is-serial-root", "L11.7", edit=put(["context", "scope"], "parallel"), expect=E)
doc("one-offered-handle", "L11.7", edit=lambda d: d.update(admissions={"h": "n", "k": "n"}, offered=["h", "k"]), expect=E)
doc("grant-is-an-object", "L11.7", edit=put(["grant"], [99, 99]), expect=E)
doc("grant-is-required", "L11.7", edit=drop("grant"), expect=E)
doc("grant-holds-naturals", "L11.7", edit=put(["grant", "W"], "99"), expect=E)
doc("entry-has-one-parameter", "L11.7", {"d(p,q)": "x; x=local p"}, expect=E)
doc("entry-has-no-rules", "L11.7", {"d(p)": "y -> x; x=local r0.y"}, expect=E)
doc("entry-is-a-definition", "L11.7", edit=put(["program", "entry"], "absent"), expect=E)
doc("canonical-is-K0", "L11.8", edit=put(["context", "descriptors", "canonical"], "K1"), expect=E, today="return")
doc("hash-is-H0", "L11.8", edit=put(["context", "descriptors", "hash"], "H1"), expect=E, today="return")
doc("document-error-before-missing-row", "L11.11 L75.2", {"d(p)": "x; x=of y truth else z; y=local p; z=local q"}, profile="a3a-pair", expect=E)
# the reader (PI 15)
doc("reader-repeated-member", "L11.12", edit=replace(b'"offered":["h"]', b'"offered":["h"],"offered":["h"]'), expect=E)
doc("reader-numeral-with-leading-zero", "L11.12", edit=replace(b'"n":1', b'"n":01'), expect=E)
doc("reader-no-escapes", "L11.12", edit=replace(b'"build":"B"', b'"build":"\\u0042"'), expect=E)
doc("reader-no-control-byte", "L11.12", edit=replace(b'"build":"B"', b'"build":"\t"'), expect=E)
doc("reader-strict-utf8", "L11.12", edit=replace(b'"build":"B"', b'"build":"\xc0\x80"'), expect=E)
doc("reader-no-true", "L11.12", edit=replace(b'"n":1', b'"n":true'), expect=E)
doc("reader-65-open-containers", "L11.12", {"d(p)": "x; x=local p", "f(q)": "a.0(" * 29 + ")" * 29 + " -> z; z=lit n"}, decl=A2, expect=E)
doc("reader-64-open-containers", "L11.12", {"d(p)": "x; x=local p", "f(q)": "a.0(" * 28 + "y" + ")" * 28 + " -> z; z=lit n"}, decl=A2, W=2, C=0)
# the pool
doc("binary-has-w-digits", "L13.1 L13.2", pool={"n": ["natural", 3, "11"]}, expect=E)
doc("binary-high-digit-is-one", "L13.2", pool={"n": ["natural", 3, "110"]}, expect=E)
doc("binary-has-a-positive-width", "L13.2", pool={"n": ["natural", 0, ""]}, expect=E)
doc("binary-has-only-digits", "L13.2", pool={"n": ["natural", 2, "21"]}, expect=E)
doc("pool-off-root-reference-resolves", "L13.4", pool={"n": 1, "t": ["tuple", ["absent"]]}, expect=E)
doc("pool-off-root-is-acyclic", "L13.4", pool={"n": 1, "t": ["tuple", ["u"]], "u": ["tuple", ["t"]]}, expect=E)
doc("pool-off-root-content-is-unique", "L13.4", pool={"n": 1, "t": ["tuple", ["n"]], "u": ["tuple", ["n"]]}, expect=E)
doc("pool-numeral-and-binary-are-one-content", "L13.4", pool={"n": 6, "m": ["natural", 3, "011"]}, expect=E)
doc("pool-equal-cases-are-one-content", "L13.4", pool={"n": 1, "t": ["case", "a", 2, 0, "n"], "u": ["case", "a", 2, 0, "n"]}, expect=E)
doc("offered-handle-maps-into-the-pool", "L102.4", edit=put(["admissions", "h"], "absent"), expect=E)
doc("unused-handle-maps-into-the-pool", "L102.4", edit=put(["admissions", "k"], "absent"), expect=E)
# the program
doc("definition-has-root-or-rules-not-both", "L15.1", {"d(p)": "x; x=local p", "f(q)": "y -> z; z=lit n"}, edit=put(["program", "definitions", "f", "root"], "z"), expect=E)
doc("definition-has-root-or-rules", "L15.1", {"d(p)": "x; x=local p", "f(q)": "z; z=local q"}, edit=drop("program", "definitions", "f", "root"), expect=E)
doc("child-names-a-site", "L15.2 L15.4", {"d(p)": "x; x=tuple y"}, expect=E)
doc("prim-knows-three-operations", "L15.3", {"d(p)": "x; x=mul y z; y=local p; z=local p"}, edit=put(["program", "definitions", "d", "sites", "x"], ["prim", "mul", ["y", "z"]]), expect=E)
doc("prim-takes-two", "L15.3", {"d(p)": "x; x=add y; y=local p"}, expect=E)
doc("a-form-has-its-exact-length", "L15.3", edit=put(["program", "definitions", "d", "sites", "x"], ["local", "d.p", 1]), expect=E)
doc("no-old-form-of-add", "L15.3", {"d(p)": "x; x=local p; y=local p; z=local p"}, edit=put(["program", "definitions", "d", "sites", "x"], ["add", "y", "z"]), expect=E)
doc("binder-resolves-in-an-uncalled-definition", "L15.4 L15.10", {"d(p)": "x; x=local p", "f(q)": "z; z=local w"}, expect=E)
doc("literal-resolves-in-an-unselected-rule", "L15.4 L15.10", {"d(p)": "x; x=local p", "f(q)": "y -> z | y -> w; z=local r0.y; w=lit absent"}, expect=E)
doc("call-names-a-definition", "L15.4", {"d(p)": "x; x=call g y; y=local p"}, expect=E)
doc("call-has-the-definitions-arity", "L15.4", {"d(p)": "x; x=call f y z; y=local p; z=local p", "f(q)": "z; z=local q"}, expect=E)
doc("site-has-one-parent", "L15.4 L15.13", {"d(p)": "x; x=tuple y z; y=tuple w; z=tuple w; w=local p"}, expect=E)
doc("tuple-may-not-repeat-a-child", "L15.11", {"d(p)": "x; x=tuple y y; y=local p"}, expect=E)
doc("get-may-not-repeat-a-child", "L15.11", {"d(p)": "x; x=get y y; y=local p"}, expect=E)
doc("call-may-not-repeat-a-child", "L15.11", {"d(p)": "x; x=call f y y; y=local p", "f(q,r)": "z; z=local q"}, expect=E)
doc("no-site-inside-itself", "L15.4", {"d(p)": "x; x=tuple y; y=tuple x"}, expect=E)
doc("no-disconnected-site", "L15.13", {"d(p)": "x; x=local p; y=local p"}, expect=E)
doc("subject-does-not-see-the-arm-binding", "L15.7", {"d(p)": "x; x=of y option 0:z else w; y=local x.b0; z=lit n; w=lit n"}, expect=E)
doc("else-does-not-see-the-arm-binding", "L15.7", {"d(p)": "x; x=of y option 0:z else w; y=local p; z=lit n; w=local x.b0"}, expect=E)
doc("other-arm-does-not-see-the-binding", "L15.6 L15.7", {"d(p)": "x; x=of y option 0:z 1:w; y=local p; z=lit n; w=local x.b0"}, expect=E)
doc("initializer-does-not-see-its-let", "L15.6", {"d(p)": "x; x=let y z; y=local x; z=lit n"}, expect=E)
doc("shared-subtree-keeps-its-scope", "L15.12", {"d(p)": "x; x=add y y; y=local z; z=let a b; a=lit n; b=lit n"}, expect=E)
doc("rule-body-does-not-see-parameters", "L15.9", {"d(p)": "x; x=local p", "f(q)": "y -> z; z=local q"}, expect=E)
doc("rule-body-does-not-see-other-rules", "L15.6", {"d(p)": "x; x=local p", "f(q)": "y -> z | w -> v; z=local r0.y; v=local r0.y"}, expect=E)
doc("pattern-has-at-most-one-child", "L15.8", {"d(p)": "x; x=local p", "f(q)": "a.0(y) -> z; z=lit n"}, decl=A2, edit=put(["program", "definitions", "f", "rules", 0, "patterns", 0, 3], [["var", "y"], ["var", "w"]]), expect=E)
doc("site-key-is-not-entry", "L15.14", {"d(p)": "entry; entry=local p"}, expect=E)
doc("site-key-has-no-dot", "L15.15", {"d(p)": "x.y; x.y=local p"}, expect=E)
doc("definition-key-has-no-dot", "L15.15", {"d(p)": "x; x=local p", "f.g(q)": "z; z=lit n"}, expect=E)
doc("parameter-has-no-dot", "L15.15", {"d(p)": "x; x=local p", "f(q.r)": "z; z=lit n"}, expect=E)
doc("pattern-variable-has-no-dot", "L15.15", {"d(p)": "x; x=local p", "f(q)": "y.w -> z; z=lit n"}, expect=E)
doc("parameter-is-no-site-of-its-definition", "L15.15", {"d(p)": "x; x=local p", "f(q)": "q; q=lit n"}, expect=E)
doc("definition-key-is-not-empty", "L15.16 L15.18", {"d(p)": "x; x=local p", "(q)": "z; z=lit n"}, expect=E)
def empty_site(d): d["program"]["definitions"]["d"] = {"parameters": ["p"], "sites": {"": ["local", "d.p"]}, "root": ""}
doc("site-key-is-not-empty", "L15.16 L15.18", edit=empty_site, expect=E)
doc("parameter-is-not-empty", "L15.16 L15.18", edit=put(["program", "definitions", "f"], {"parameters": [""], "sites": {"z": ["literal", "n"]}, "root": "z"}), expect=E)
doc("pattern-variable-is-not-empty", "L15.16 L15.18", {"d(p)": "x; x=local p", "f(q)": "y -> z; z=lit n"}, edit=put(["program", "definitions", "f", "rules", 0, "patterns", 0, 1], ""), expect=E)
doc("parameters-are-distinct", "L15.17 L15.18", {"d(p)": "x; x=local p", "f(q,q)": "z; z=lit n"}, expect=E)
doc("parameters-are-distinct-with-rules", "L15.17 L15.18", {"d(p)": "x; x=local p", "f(q,q)": "y, w -> z; z=lit n"}, expect=E)
doc("parameter-is-not-entry", "L15.17 L15.18", {"d(p)": "x; x=local p", "f(entry)": "z; z=lit n"}, expect=E)
doc("parameter-is-not-entry-with-rules", "L15.17 L15.18", {"d(p)": "x; x=local p", "f(entry)": "y -> z; z=lit n"}, expect=E)
for word, mark in (("dot", "."), ("opening-parenthesis", "("), ("closing-parenthesis", ")"), ("comma", ","), ("opening-bracket", "⟨"), ("closing-bracket", "⟩")):
    doc("choice-name-has-no-" + word, "L15.20 L15.21", decl=[("a" + mark, 1)], expect=E)
# the schedule
for n, s in {"stop-target-definition-is-known": (["g", "x", 1], "hold"), "stop-target-site-is-known": (["d", "y", 1], "hold"), "stop-target-visit-is-positive": (["d", "x", 0], "hold"), "stop-phase-is-one-of-three": (["d", "x", 1], "before-hold")}.items():
    doc(n, "L120.5 L120.6" + (" L122.1" if "phase" in n else ""), stop=s, expect=E)
doc("stop-target-is-not-a-let", "L120.6", {"d(p)": "x; x=let y z; y=local p; z=lit n"}, stop=(["d", "x", 1], "commit"), expect=E)
doc("stop-target-is-not-an-analysis", "L120.6", {"d(p)": "x; x=of y truth else z; y=local p; z=lit n"}, stop=(["d", "x", 1], "commit"), expect=E)
doc("stop-target-is-not-another-entry", "L120.5 L120.6", {"d(p)": "x; x=call f y; y=local p", "f(q)": "z; z=local q"}, stop=(["f", "entry", 1], "commit"), expect=E)
doc("schedule-has-three-members", "L120.1", stop=(["d", "x", 1], "hold"), edit=put(["context", "schedule", "extra"], 1), expect=E)
doc("schedule-word-is-exact", "L120.1", edit=put(["context", "schedule"], "none"), expect=E)
# ---- 2. Grounds and reports (E3-d) ----
def report(category, cause, locus, **more): return dict(category=category, cause=cause, locus=locus, **more)
occ = lambda d, s, kind="occurrence": dict(kind=kind, definition=d, occurrence=s)
X = "linked-exact"
doc("report-no-grant-at-all", "L81 L102.1 L75.5", edit=put(["grant"], {}), expect=report("configuration", "missing-required-grant", dict(kind="export", export="b")))
doc("report-visit-zero", "L82", sel=("d", "x", 0), observer=X, expect=report("configuration", "visit-zero", dict(kind="selection", selection=["d", "x", 0])))
doc("report-unknown-site", "L83 L102.8", sel=("d", "y", 1), observer=X, expect=report("configuration", "unknown-occurrence", dict(kind="selection", selection=["d", "y", 1])))
doc("report-unknown-definition", "L83 L102.8", sel=("g", "x", 1), observer=X, expect=report("configuration", "unknown-occurrence", dict(kind="selection", selection=["g", "x", 1])))
doc("two-grounds-visit-zero-at-an-unknown-site", "L102.7 L75.4", sel=("d", "y", 0), observer=X, expect="2 grounds")
doc("report-selected-let-is-structural", "L84 L102.9", {"d(p)": "x; x=let y z; y=local p; z=lit n"}, sel=("d", "x", 1), observer=X, expect=report("admission", "structural-selection", dict(kind="selection", selection=["d", "x", 1])))
doc("report-selected-analysis-is-structural", "L84 L102.9", {"d(p)": "x; x=of y truth else z; y=local p; z=lit n"}, sel=("d", "x", 1), observer=X, expect=report("admission", "structural-selection", dict(kind="selection", selection=["d", "x", 1])))
doc("report-selected-inner-entry-is-structural", "L84 L102.9 L102.10", {"d(p)": "x; x=call f y; y=local p", "f(q)": "z; z=local q"}, sel=("f", "entry", 1), observer=X, expect=report("admission", "structural-selection", dict(kind="selection", selection=["f", "entry", 1])))
doc("report-unadmitted-handle", "L85 L102.3 L102.5", edit=put(["offered"], ["k"]), expect=report("admission", "unadmitted-handle", dict(kind="handle", admission_map="M", offered=["k"])))
doc("report-builtin-choice-redeclared", "L86 L106.13", decl=[("a", 1), ("order", 3)], expect=report("admission", "built-in-choice-redeclared", dict(kind="declaration", declaration_position=1), choice="order"))
doc("report-duplicate-declaration", "L86 L104.2 L104.3", {"d(p)": "x; x=of y a 0:z 7:w; y=local p; z=lit n; w=lit n"}, pool={"c": ["case", "a", 2, 1, "n"], "n": 1}, decl=[("a", 2), ("b", 1), ("a", 3)], expect=report("admission", "duplicate-choice-declaration", dict(kind="declaration", declaration_position=2), choice="a"))
doc("report-choice-outside-the-program-in-the-input", "L87 L104.8 L110.7 L110.8", pool={"o": ["tuple", ["n", "c"]], "n": 1, "c": ["case", "z", 2, 1, "n"]}, expect=report("admission", "choice-descriptor-outside-program", dict(kind="input", reference="o", handle="h"), alternative=1, catalogue_reference="c", choice="z", count=2, path=["o", "c"]))
doc("report-choice-of-another-count-in-a-literal", "L87 L104.4 L104.9", {"d(p)": "x; x=lit c"}, pool={"n": 1, "c": ["case", "a", 3, 1, "n"]}, decl=A2, expect=report("admission", "choice-descriptor-outside-program", dict(kind="literal", reference="c", definition="d", occurrence="x", site="d.x"), alternative=1, catalogue_reference="c", choice="a", count=3, path=["c"]))
doc("report-number-outside-its-count-in-a-reserved-root", "L87 L13.7", pool={"n": 1, "c": ["case", "a", 2, 2, "n"]}, decl=A2, builtin=["c"], expect=report("admission", "root-case-number-out-of-range", dict(kind="builtin", reference="c"), alternative=2, catalogue_reference="c", choice="a", count=2, path=["c"]))
doc("no-ground-for-a-choice-off-root", "L13.8 L15.19", pool={"n": 1, "": ["case", "z", 2, 3, "n"]}, W=2, C=0)
doc("four-grounds-along-repeated-paths", "L104.4 L104.5 L104.6 L104.7 L13.5", pool={"o": ["tuple", ["c", "c"]], "n": 1, "c": ["case", "z", 2, 2, "n"]}, expect="4 grounds")
doc("three-grounds-below-a-faulty-case", "L13.7 L104.5 L104.6", pool={"o": ["case", "z", 1, 0, "c"], "n": 1, "c": ["case", "a", 3, 4, "n"]}, decl=A2, expect="3 grounds")
doc("three-roots-of-one-faulty-case", "L13.5 L104.7", {"d(p)": "x; x=let y z; y=lit c; z=local p"}, pool={"c": ["case", "z", 1, 0, "n"], "n": 1}, builtin=["c"], expect="3 grounds")
doc("report-undeclared-choice-in-a-constructor", "L88 L15.10", {"d(p)": "x; x=local p", "f(q)": "y; y=case z 0 w; w=local q"}, expect=report("admission", "undeclared-choice", occ("f", "y", "constructor"), choice="z", alternative=0))
doc("report-constructor-number-out-of-range", "L89 L106.1", {"d(p)": "x; x=case a 2 y; y=local p"}, decl=A2, expect=report("admission", "case-number-out-of-range", occ("d", "x", "constructor"), choice="a", alternative=2, count=2))
doc("report-undeclared-choice-in-an-analysis", "L90", {"d(p)": "x; x=of y z 0:w; y=local p; w=lit n"}, expect=report("admission", "undeclared-analysis-choice", occ("d", "x"), choice="z"))
doc("report-repeated-branch-number", "L91 L106.13", {"d(p)": "x; x=of y a 0:z 1:u 1:v; y=local p; z=lit n; u=lit n; v=lit n"}, decl=A2, expect=report("admission", "duplicate-branch-number", occ("d", "x"), choice="a", position=2, alternative=1, count=2))
doc("report-branch-number-out-of-range", "L91", {"d(p)": "x; x=of y a 2:z else u; y=local p; z=lit n; u=lit n"}, decl=A2, expect=report("admission", "branch-number-out-of-range", occ("d", "x"), choice="a", position=0, alternative=2, count=2))
doc("two-grounds-repeated-branch-of-an-undeclared-choice", "L106.2", {"d(p)": "x; x=of y z 0:u 0:v; y=local p; u=lit n; v=lit n"}, expect="2 grounds")
doc("report-uncovered-analysis", "L92 L106.3", {"d(p)": "x; x=of y a 1:z; y=local p; z=lit n"}, decl=A3, expect=report("admission", "incomplete-case-coverage", occ("d", "x")))
doc("analysis-of-an-empty-choice-is-covered", "L106.4 L106.5", {"d(p)": "x; x=of y z; y=local p"}, decl=[("z", 0)], W=2, C=0)
doc("three-grounds-with-an-empty-choice", "L106.5", {"d(p)": "x; x=of y z 0:u else v; y=local p; u=case z 0 w; w=local p; v=lit n", "f(q)": "z.0(k), j -> r; r=lit n"}, decl=[("z", 0)], edit=put(["program", "definitions", "f", "parameters"], ["q", "s"]), expect="3 grounds")
doc("report-definition-with-no-rules", "L93 L106.6", {"d(p)": "x; x=local p"}, edit=put(["program", "definitions", "f"], {"parameters": ["q"], "sites": {}, "rules": []}), expect=report("admission", "empty-rule-definition", dict(kind="definition", definition="f")))
doc("report-head-arity", "L94 L106.13", {"d(p)": "x; x=local p", "f(q)": "y -> z | u, w -> v; z=lit n; v=lit n"}, expect=report("admission", "rule-head-arity", dict(kind="rule-head", definition="f", rule=1), expected=1, observed=2))
doc("report-repeated-pattern-variable", "L95 L106.8 L106.9 L106.10 L106.12", {"d(p)": "x; x=local p", "f(q,r)": "y, a.1(y) -> z | y, w -> v; z=local r0.y; v=local r1.y"}, decl=A2, expect=report("admission", "duplicate-pattern-variable", dict(kind="rule-head", definition="f", rule=0, parameter_position=2, payload_depth=1), variable="y"))
doc("report-undeclared-choice-in-a-pattern", "L96", {"d(p)": "x; x=local p", "f(q)": "a.0(z.1(y)) -> v; v=lit n"}, decl=A2, expect=report("admission", "undeclared-pattern-choice", dict(kind="rule-head", definition="f", rule=0, parameter_position=1, payload_depth=1), choice="z"))
doc("report-pattern-number-out-of-range", "L97", {"d(p)": "x; x=local p", "f(q)": "a.2(y) -> v; v=lit n"}, decl=A2, expect=report("admission", "pattern-alternative-out-of-range", dict(kind="rule-head", definition="f", rule=0, parameter_position=1, payload_depth=0), choice="a", alternative=2, count=2))
doc("seven-grounds-in-heads", "L106.7 L106.8 L106.12 L104.1", {"d(p)": "x; x=local p", "f(q)": "y, y, a.5(y) -> v | b.0(y), y -> w; v=lit n; w=lit n"}, decl=A2, expect="7 grounds")
# the second `option` redeclares a built-in choice and repeats an earlier name: read literally, two grounds
doc("five-grounds-in-declarations", "L104.1 L13.9", decl=[("option", 2), ("option", 3), ("a", 1), ("a", 1), ("a", 2)], expect="5 grounds")
doc("report-analysis-without-a-row", "L98 L9.12 L106.14 L106.15 L9.8", {"d(p)": "x; x=local p", "f(q)": "z; z=of w truth else v; w=local q; v=lit n"}, profile="a3a-pair", expect=report("profile", "missing-operation-row", occ("f", "z"), operation="analysis", profile="a3a-pair"))
doc("report-rules-without-a-row", "L98 L9.12 L106.14 L106.15 L9.8", {"d(p)": "x; x=local p", "f(q)": "y -> z | y -> w; z=local r0.y; w=lit n"}, profile="a3a-pair", expect=report("profile", "missing-operation-row", dict(kind="definition", definition="f"), operation="rule-selection", profile="a3a-pair"))
doc("two-grounds-row-and-grant", "L75.3 L102.1", {"d(p)": "x; x=of w truth else v; w=local p; v=lit n"}, profile="a3a-pair", edit=drop("grant", "C"), expect="2 grounds")
doc("local-spelled-like-two-binders", "L106.11", {"d(p)": "x; x=local p", "f(q)": "b0, b0 -> r0; r0=of y truth 0:u else v; y=lit n; u=local r0.b0; v=lit n"}, edit=put(["program", "definitions", "f", "parameters"], ["q", "s"]), expect=E)
doc("ordinary-ignores-the-selection", "L102.6 L116.4", sel=("nowhere", "none", 0), observer="ordinary", W=2, C=0)
doc("zero-grant-is-present", "L102.2", W=0, C=0)
doc("selected-site-is-never-reached", "L102.11 L116.5", {"d(p)": "x; x=of y truth 0:u else v; y=local p; u=lit n; v=lit n"}, sel=("d", "u", 1), W=5, C=1)
# B14
doc("operand-of-sub-is-an-analysis", "L112.4", {"d(p)": "x; x=sub y z; y=of u truth else v; u=local p; v=lit n; z=lit n"}, expect="analysis as operand")
doc("operand-of-add-ends-in-an-analysis-through-lets", "L112.4 L112.5", {"d(p)": "x; x=add y z; y=lit n; z=let a b; a=lit n; b=let c e; c=lit n; e=of u truth else v; u=local p; v=lit n"}, W=0, C=0, expect="analysis as operand")
doc("operand-in-a-called-definition-is-an-analysis", "L112.2", {"d(p)": "x; x=call f y; y=local p", "f(q)": "x; x=call g y; y=local q", "g(r)": "x; x=length y; y=of u truth else v; u=local r; v=lit n"}, expect="analysis as operand")
doc("screen-ends-at-the-first-head-of-variables", "L112.1 L112.3 L112.6", {"d(p)": "x; x=add l i; l=let a b; a=of t truth else o; t=lit n; o=lit n; b=local l; i=call f y; y=local p",
    "f(q)": "a.0(y) -> u | y -> v | y -> w; u=lit n; v=of s truth else k; s=local r1.y; k=lit n; w=length m; m=of z truth else j; z=lit n; j=lit n", "g(q)": "x; x=length y; y=of u truth else v; u=local q; v=lit n"}, decl=A2)
# ---- 3. Runs (E3-b, E3-c) ----
T0, NO = {"e": ["tuple", []]}, {"none": ["case", "option", 2, 0, "e"]}
# rules
doc("the-first-fitting-rule-wins", "L69.3 L41", {"d(p)": "x; x=call f y; y=local p", "f(q)": "a.0(u) -> s | a.0(b.0(v)) -> t | w -> k; s=lit one; t=lit two; k=lit three"},
    {"o": ["case", "a", 2, 0, "i"], "i": ["case", "b", 1, 0, "one"], "one": 1, "two": 2, "three": 3}, decl=[("a", 2), ("b", 1)], W=5, C=0)
doc("a-self-call-tries-the-first-rule-again", "L69.3 L71.2", {"d(p)": "x; x=call f y; y=local p", "f(q)": "a.0(x) -> r | a.1(z) -> c; r=local r0.x; c=call f k; k=local r1.z"},
    {"o": ["case", "a", 2, 1, "i"], "i": ["case", "a", 2, 0, "n"], "n": 7}, decl=A2)
doc("a-head-fits-only-as-a-whole", "L69.3 L69.4 L69.6 L41", {"d(p)": "x; x=call f y z; y=local p; z=lit m",
    "f(q,r)": "b.0(u), v -> k0 | a.1(u), v -> k1 | a.0(b.0(b.0(u))), v -> k2 | a.0(u), a.0(v) -> k3 | a.0(b.0(u)), v -> t; k0=lit n; k1=lit n; k2=lit n; k3=lit n; t=tuple s w; s=local r4.u; w=local r4.v"},
    {"o": ["case", "a", 2, 0, "i"], "i": ["case", "b", 2, 0, "n"], "n": 5, "m": 6}, decl=AB)
doc("a-head-without-child-asks-for-the-empty-tuple", "L69.5 L15.8", {"d(p)": "x; x=tuple x1 x2 x3; x1=call f y1; y1=lit c1; x2=call f y2; y2=lit c2; x3=call f y3; y3=lit c3", "f(q)": "a.0() -> k | w -> r; k=lit n; r=local r1.w"},
    {"n": 1, "c1": ["case", "a", 2, 0, "n"], "c2": ["case", "a", 2, 0, "t"], "t": ["tuple", ["n"]], "c3": ["case", "a", 2, 0, "e"], **T0}, decl=A2)
doc("a-head-without-child-takes-a-formed-empty-tuple", "L69.5", {"d(p)": "x; x=call f y; y=case a 0 z; z=tuple", "f(q)": "a.0() -> k | w -> r; k=lit n; r=local r1.w"}, decl=[("a", 1)], W=8, C=3)
doc("no-rule-fits-the-latest-call-is-named", "L69.8 L71.5 L42 L116.13 L116.14 L116.16", {"d(p)": "x; x=call f y z; y=local p; z=lit m", "f(q,r)": "a.0(u), v -> c; c=call f k l; k=local r0.v; l=local r0.u"},
    {"o": ["case", "a", 2, 0, "t"], "t": ["tuple", ["m", "m"]], "m": 3}, decl=A2, W=7, C=0)
doc("a-failure-ends-everything-without-a-cut", "L69.11 L69.12", {"d(p)": "x; x=of y option else z; y=tuple a b; a=add c e; c=lit n; e=call f g; g=local p; b=lit n; z=lit n", "f(q)": "option.1(u) -> v; v=local r0.u"})
doc("a-refused-call-with-rules-tries-none", "L69.2 L122.11", {"d(p)": "x; x=call f y; y=local p", "f(q)": "u -> v; v=local r0.u"}, W=2)
doc("rules-bind-parts-and-share-them", "L15.6 L41", {"d(p)": "x; x=call f y z; y=local p; z=lit m", "f(q,r)": "a.1(a.0(u)), v -> t; t=tuple s w s2; s=local r0.v; w=local r0.u; s2=local r0.v"},
    {"o": ["case", "a", 2, 1, "i"], "i": ["case", "a", 2, 0, "e"], **T0, "m": 2}, decl=A2)
doc("two-rules-may-not-share-a-body", "L15.4 L15.13", {"d(p)": "x; x=local p", "f(q)": "a.0(u) -> k | w -> k; k=lit n"}, decl=A2, expect=E)
# analyses
doc("an-arm-is-found-by-number-and-bound-by-position", "L67.2 L15.6 L29", {"d(p)": "x; x=of y a 2:u 0:v else w; y=local p; u=tuple r s; r=local x.b0; s=local x.b0; v=lit n; w=lit n"}, {"o": ["case", "a", 3, 2, "n"], "n": 5}, decl=A3)
doc("an-unmapped-number-runs-else", "L67.3", {"d(p)": "x; x=of y a 0:v else w; y=local p; v=local x.b0; w=lit m"}, {"o": ["case", "a", 3, 2, "n"], "n": 5, "m": 6}, decl=A3, W=3, C=0)
doc("another-subject-gives-none-without-else", "L67.4 L65.3 L29", {"d(p)": "x; x=tuple a b c; a=of a1 a 0:a2 else a3; a1=lit n; a2=lit m; a3=lit m; b=of b1 a 0:b2 else b3; b1=lit e; b2=lit m; b3=lit m; c=of c1 a 0:c2 else c3; c1=local p; c2=lit m; c3=lit m"},
    {"o": ["case", "b", 2, 0, "n"], "n": 5, "m": 6, **T0}, decl=AB)
doc("a-bare-none-in-every-place", "L65.3 L65.4 L49.2 L63.2", {"d(p)": "x; x=tuple c g f; c=case option 1 c1; c1=of c2 truth else c3; c2=local p; c3=lit n; g=of g1 option 0:g2 else g3; g1=of g4 truth else g5; g4=local p; g5=lit n; g2=local g.b0; g3=lit n; f=call h k; k=of k1 truth else k2; k1=local p; k2=lit n", "h(q)": "z; z=local q"})
doc("a-call-names-the-payment-behind-each-argument", "L65.5 L65.6 L65.7 L65.8 L65.9 L65.10", {"d(p)": "x; x=call g a b c e; a=let a1 a2; a1=lit n; a2=let a3 a4; a3=lit n; a4=local a; b=call h b1; b1=local p; c=of c1 a 0:c2 else c3; c1=local p; c2=local c.b0; c3=lit n; e=of e1 truth else e2; e1=lit n; e2=lit n",
    "g(q,r,s,t)": "u -> v; v=lit n", "h(q)": "z; z=lit n"}, {"o": ["case", "a", 2, 0, "n"], "n": 5}, decl=A2, edit=put(["program", "definitions", "g"], {"parameters": ["q", "r", "s", "t"], "rules": [{"patterns": [["var", v] for v in "qrst"], "body": "v"}], "sites": {"v": ["local", "g.r0.t"]}}))
doc("cuts-close-open-subjects-inside-out", "L69.13 L49.3 L49.5", {"d(p)": "x; x=of y option else z; y=of u option else v; u=tuple a b; a=add c e; c=lit n; e=lit n; b=lit n; v=lit n; z=lit n"}, W=3)
doc("a-cut-below-a-call-names-the-callers-open-subject", "L69.13", {"d(p)": "x; x=of y option else z; y=call f u; u=local p; z=lit n", "f(q)": "x; x=of y option else z; y=tuple a b; a=local q; b=lit n; z=lit n"}, W=4)
# calls and jumps
doc("a-loop-that-ends", "L71.2 L71.4 L3.5 L26 L67.1 L3.4", {"d(p)": "x; x=tuple y; y=call f z; z=local p", "f(q)": "x; x=let y z; y=local q; z=of w a 0:u 1:v; w=local x; u=local z.b0; v=call f k; k=local z.b1"},
    {"o": ["case", "a", 2, 1, "i"], "i": ["case", "a", 2, 1, "j"], "j": ["case", "a", 2, 0, "n"], "n": 4}, decl=A2, sel=("f", "v", 2))
doc("a-visit-counts-events-not-entries", "L3.4 L116.5 L15.5", {"d(p)": "x; x=call f y; y=local p", "f(q)": "a.0(u) -> t | v -> w; t=tuple s; s=call f k; k=local r0.u; w=local r1.v"},
    {"o": ["case", "a", 1, 0, "i"], "i": ["case", "a", 1, 0, "n"], "n": 6}, decl=[("a", 1)], sel=("f", "t", 2))
doc("arguments-are-obtained-in-written-order", "L25 L49.1 L26 L65.13", {"d(p)": "x; x=call f a b; b=lit m; a=local p", "f(q,r)": "x; x=tuple y z; z=local q; y=local r"}, {"n": 1, "m": 2})
doc("a-cut-in-the-second-argument", "L25 L49.1", {"d(p)": "x; x=call f a b c; a=local p; b=tuple; c=lit n", "f(q,r,s)": "x; x=local q"}, W=2)
# prices
doc("prices-of-add", "L23 L19.3 L19.4", {"d(p)": "x; x=tuple a b c; a=add a1 a2; a1=lit zero; a2=lit zero; b=add b1 b2; b1=lit six; b2=lit six; c=add c1 c2; c1=lit six; c2=lit one"}, {"zero": 0, "one": 1, "six": 6}, W=200)
doc("prices-of-sub", "L44", {"d(p)": "x; x=tuple a b c e; a=sub a1 a2; a1=lit one; a2=lit six; b=sub b1 b2; b1=lit six; b2=lit six; c=sub c1 c2; c1=lit six; c2=lit one; e=sub e1 e2; e1=lit eight; e2=lit six"}, {"one": 1, "six": 6, "eight": 8}, W=200)
doc("prices-of-compare", "L30 L31 L49.11 L49.12 L49.13", {"d(p)": "x; x=tuple a b c e f; a=compare a1 a2; a1=lit one; a2=lit six; b=compare b1 b2; b1=lit six; b2=lit one; c=compare c1 c2; c1=lit six; c2=lit six; e=compare e1 e2; e1=lit six; e2=lit seven; f=compare f1 f2; f1=lit seven; f2=lit five"}, {"one": 1, "five": 5, "six": 6, "seven": 7}, W=200)
KINDS = {"n": 5, "t": ["tuple", ["n", "n", "n"]], "c": ["case", "a", 2, 1, "n"]}
for op, line in (("add", "L24"), ("sub", "L45"), ("compare", "L32")):
    doc("wrong-kinds-in-" + op, line + " L49.8 L49.9 L49.10", {"d(p)": "x; x=tuple a b e; a=%s a1 a2; a1=lit n; a2=lit t; b=%s b1 b2; b1=lit c; b2=lit n; e=%s e1 e2; e1=lit t; e2=lit c" % (op, op, op)}, KINDS, decl=A2)
doc("get-inside-and-outside", "L33 L34 L51.4 L51.5 L51.6", {"d(p)": "x; x=tuple a b c e f; a=get a1 a2; a1=local p; a2=lit zero; b=get b1 b2; b1=local p; b2=lit two; c=get c1 c2; c1=local p; c2=lit three; e=get e1 e2; e1=local p; e2=lit four; f=get f1 f2; f1=lit e; f2=lit zero"},
    {"t": ["tuple", ["two", "three", "four"]], "zero": 0, "two": 2, "three": 3, "four": 4, **T0})
doc("wrong-kinds-in-get", "L35", {"d(p)": "x; x=tuple a b c; a=get a1 a2; a1=lit n; a2=lit n; b=get b1 b2; b1=lit c; b2=lit n; c=get c1 c2; c1=lit t; c2=lit c"}, KINDS, decl=A2)
doc("prices-of-length", "L36 L37", {"d(p)": "x; x=tuple a b c e; a=length a1; a1=lit e; b=length b1; b1=lit t; c=length c1; c1=lit n; e=length e1; e1=lit c"}, {**KINDS, **T0}, decl=A2)
doc("prices-of-tuple-and-case", "L27 L47 L9.4 L15.11", {"d(p)": "x; x=tuple a b c; a=tuple; b=case a 1 b1; b1=lit n; c=case a 0 c1; c1=case a 1 c2; c2=lit n"}, KINDS, decl=A2)
doc("one-site-at-both-places-of-a-prim", "L15.5 L15.11 L15.12", {"d(p)": "x; x=add y y; y=let a b; a=local p; b=add c c; c=local y"}, {"n": 3}, W=200, sel=("d", "c", 3))
doc("wide-numbers", "L19.6", {"d(p)": "x; x=tuple a b c e; a=add a1 a2; a1=local p; a2=lit one; b=sub b1 b2; b1=lit big; b2=lit one; c=compare c1 c2; c1=local p; c2=lit low; e=add e1 e2; e1=lit six; e2=lit one"},
    {"m": 2**64 - 1, "one": 1, "big": 2**64, "low": 2**64 - 2, "six": 10**18 + 6}, W=2000, C=300)
# refusals
for name, x, y, c in (("add-equal-widths", 2, 3, 2), ("add-other-widths", 6, 1, 3), ("add-zeros", 0, 0, 0)):
    for op in ("add",): doc("cut-of-work-in-" + name, "L53.2 L53.3 L53.4 L53.7 L53.8", {"d(p)": "x; x=add y z; y=lit x; z=lit y"} if x != y else {"d(p)": "x; x=add y y; y=lit x"}, {"x": x, "y": y} if x != y else {"x": x}, W=20, C=c)
for name, x, y, c in (("sub-smaller", 1, 6, 0), ("sub-equal-widths", 6, 5, 1), ("sub-one-wider", 6, 3, 0), ("sub-much-wider", 9, 1, 2)):
    doc("cut-of-work-in-" + name, "L53.2 L53.3 L53.5 L53.7 L53.8", {"d(p)": "x; x=sub y z; y=lit x; z=lit y"}, {"x": x, "y": y}, W=20, C=c)
doc("cut-of-construction-after-sizing", "L53.10 L53.11 L51.3", {"d(p)": "x; x=add y y; y=lit n"}, {"n": 2}, W=99, C=2)
doc("cut-of-work-and-construction-names-work", "L51.1 L51.2", {"d(p)": "x; x=tuple y z; y=lit n; z=lit n"}, W=6, C=1)
doc("cut-of-construction-in-a-case", "L51.1 L51.2", {"d(p)": "x; x=case truth 0 y; y=lit n"}, W=99, C=1)
doc("cut-of-construction-in-a-length", "L51.2 L36", {"d(p)": "x; x=length y; y=lit e"}, {"e": ["tuple", []]}, W=99, C=0)
doc("cut-of-work-in-get-reads-no-position", "L51.4", {"d(p)": "x; x=get y z; y=lit t; z=lit n"}, {"n": 1, "t": ["tuple", ["n", "n"]]}, W=5, C=0)
doc("cut-of-entry", "L46", W=0, C=5)
# names
doc("names-of-formed-values", "L59.6 L59.7 L59.8 L59.9", {"d(p)": "x; x=tuple a b c e f; a=sub a1 a1; a1=lit one; b=sub b1 b1; b1=lit one; c=tuple c1; c1=add c2 c2; c2=lit one; e=add e1 e1; e1=lit one; f=tuple f1; f1=add f2 f2; f2=lit one"}, {"one": 1}, W=300)
doc("names-of-values-in-the-document", "L59.2 L59.3 L59.5 L59.10 L11.25", {"d(p)": "x; x=tuple a b c e g; a=sub a1 a1; a1=lit two; b=tuple b1; b1=lit two; c=tuple; e=case option 0 e1; e1=tuple; g=add g1 g1; g1=lit two"},
    {"r": ["tuple", ["t", "o"]], "t": ["tuple", ["two"]], "o": ["case", "option", 2, 0, "u"], "u": ["tuple", []], "two": 2, "z": ["natural", 1, "0"], "four": ["natural", 3, "001"], "off": ["tuple", ["z"]]}, W=300, sel=("d", "g", 1))
doc("names-of-the-builtin-constants", "L59.4 L13.6 L11.25", {"d(p)": "x; x=tuple a b c; a=tuple; b=case option 0 b1; b1=tuple; c=length c1; c1=lit one"}, {"one": 1, "u": ["tuple", []]}, W=50)
doc("an-off-root-tuple-lends-no-name", "L59.2 L59.3", {"d(p)": "x; x=tuple y; y=local p"}, {"one": 1, "t": ["tuple", ["one"]]}, W=6, C=2)
doc("a-reserved-tuple-lends-its-name", "L11.15 L59.3 L11.17", {"d(p)": "x; x=tuple y; y=local p"}, {"one": 1, "t": ["tuple", ["one"]]}, W=6, C=2, builtin=["t", "t"])
doc("names-in-a-get-of-formed-parts", "L59.7 L59.9", {"d(p)": "x; x=tuple g l; g=get t i; t=tuple a b; a=local p; b=lit one; i=sub i1 i1; i1=lit one; l=get l1 l2; l1=lit r; l2=sub l3 l3; l3=lit one"},
    {"one": 1, "zero": 0, "r": ["tuple", ["one", "one"]]}, W=300)
doc("names-of-formed-values-in-analysis-and-rules", "L59.7 L59.9 L59.8", {"d(p)": "x; x=call f y z; y=case a 0 y1; y1=tuple y2; y2=local p; z=of z1 a 0:z2 else z3; z1=case a 0 z4; z4=tuple z5; z5=lit one; z2=local z.b0; z3=lit one",
    "f(q,r)": "a.1(u), v -> k | a.0(u), v -> c; k=lit one; c=call f c1 c2; c1=local r1.u; c2=local r1.v"}, {"one": 1, "r": ["case", "a", 2, 0, "t"], "t": ["tuple", ["one"]]}, decl=A2, builtin=["r"])
# observation
doc("selected-commit-is-sampled-at-once", "L116.5 L116.17", {"d(p)": "x; x=tuple a b; a=tuple c; c=local p; b=lit n"}, sel=("d", "a", 1), W=12, C=7)
doc("selected-event-is-refused", "L116.5 L124.13", {"d(p)": "x; x=tuple a; a=local p"}, sel=("d", "x", 1), W=3, C=5)
doc("sample-stays-when-the-run-is-cut", "L116.5 L116.6", {"d(p)": "x; x=tuple a; a=local p"}, sel=("d", "a", 1), W=3, C=5)
doc("shared-parts-are-printed-and-read-again", "L116.15 L116.16 L110.4 L110.5", {"d(p)": "x; x=tuple a b; a=local p; b=local p"}, {"o": ["case", "q é", 2, 1, "t"], "t": ["tuple", ["n", "n"]], "n": 10}, decl=[("q é", 2)])
doc("context-is-copied", "L116.8 L116.9 L126.1 L110.2 L110.3 L9.9 L9.10 L126.3", {"d(p)": "x; x=local p", "f(q)": "a.0(u) -> v | w -> v2; v=lit n; v2=lit n", "g(q)": "truth.0(u) -> v; v=lit n"}, {"n": 0}, decl=[("b", 1), ("a", 2), ("Z", 0), ("é", 4)], W=2, C=0)
doc("no-manifest-without-the-rows", "L116.9 L9.10 L9.7", profile="a3a-pair", W=2, C=0)
doc("empty-manifest-with-the-rows", "L126.3 L9.9", W=2, C=0)
# interruption
ADD = {"d(p)": "x; x=tuple l y; l=lit n; y=add z w; z=lit n; w=lit m"}
for q, more in (("before-quote", "L122.4 L124.4 L124.5"), ("hold", "L122.5 L122.6 L124.6 L124.7 L124.8 L124.10"), ("commit", "L122.7 L122.8 L124.9")):
    doc("stop-%s-at-an-add" % q, "L120.7 L122.1 L122.2 L122.3 " + more, ADD, {"n": 1, "m": 2}, stop=(["d", "y", 1], q), sel=("d", "y", 1))
    doc("stop-%s-at-a-call-with-rules" % q, "L122.10 L122.2 L128.3 L69.13 " + more, {"d(p)": "x; x=of y truth else z; y=call f a b; a=local p; b=lit n; z=lit n", "f(q,r)": "u, v -> w; w=local r0.u"}, stop=(["d", "y", 1], q), sel=("d", "a", 1), W=20, C=4)
    doc("stop-%s-at-the-second-visit" % q, "L120.4 L3.4 L122.3", {"d(p)": "x; x=call f a; a=tuple b; b=call f c; c=local p", "f(q)": "y; y=tuple z; z=local q"}, stop=(["f", "y", 2], q), sel=("f", "y", 1))
doc("stop-at-the-entry", "L120.5 L122.3", stop=(["d", "entry", 1], "commit"))
doc("stop-that-is-never-reached", "L120.8 L120.3", stop=(["d", "x", 2], "hold"), W=2, C=0)
doc("stop-in-a-refused-event", "L120.8 L122.2", {"d(p)": "x; x=tuple y; y=local p"}, stop=(["d", "x", 1], "hold"), W=2)
# ---- 4. Written after the first look at the faults of reading and admission, to close gaps ----
def doubling(k, first): return {**{"x%d" % i: ["tuple", ["x%d" % (i - 1)] * 2] for i in range(1, k + 1)}, "x0": first}
doc("root-walk-has-a-bound", "L104.10 L75.2", {"d(p)": "x; x=local p"}, {"n": 1, "o": ["tuple", ["c", "x16"]], "c": ["case", "z", 1, 0, "n"], **doubling(16, 2)}, input="o", expect=E)
NEAR = ["x15", "x14", "x9", "x8", "x6", "x4", "x1", "x0"]                         # 99,998 entries; with the tuple over them 99,999
doc("root-walk-of-exactly-100000-entries", "L104.10", {"d(p)": "x; x=lit n"}, {"o": ["tuple", NEAR], "n": 1, **doubling(15, 2), "y": ["tuple", ["n", "x1", "n"]]}, builtin=["y"], W=2, C=0)
doc("root-walk-of-100001-entries", "L104.10 L75.2", {"d(p)": "x; x=lit n"}, {"o": ["tuple", NEAR + ["x0"]], "n": 1, **doubling(15, 2)}, W=2, C=0, expect=E)
doc("reserved-grounds-stop-at-a-bound", "L104.10", pool={"n": 1, **doubling(17, ["case", "z", 1, 0, "n"])}, builtin=["x17"], expect=E)
doc("65536-grounds-below-a-reserved-root", "L104.7 L104.10", pool={"n": 1, **doubling(16, ["case", "z", 1, 0, "n"])}, builtin=["x16"], expect="65536 grounds")
doc("grounds-come-before-the-screen", "L75.7 L108.2 L108.3", {"d(p)": "x; x=length y; y=of u truth else v; u=local p; v=lit n"}, edit=put(["offered"], ["k"]), expect=report("admission", "unadmitted-handle", dict(kind="handle", admission_map="M", offered=["k"])))
doc("four-grounds-of-three-kinds", "L75.3 L75.4 L108.1", {"d(p)": "x; x=case a 7 y; y=local p"}, {"o": ["tuple", ["c", "c"]], "c": ["case", "z", 1, 0, "n"], "n": 1}, decl=A2, edit=put(["grant"], {"W": 1}), expect="4 grounds")
doc("selected-site-in-an-unselectable-rule", "L102.11", {"d(p)": "x; x=local p", "f(q)": "y -> z | y -> w; z=lit n; w=lit n"}, sel=("f", "w", 1), W=2, C=0)
doc("report-redeclared-choice-resolves-to-nothing", "L104.2 L104.3 L86", {"d(p)": "x; x=case order 9 y; y=local p"}, decl=[("order", 3)], expect=report("admission", "built-in-choice-redeclared", dict(kind="declaration", declaration_position=0), choice="order"))
doc("four-grounds-below-a-reserved-root", "L104.7 L13.5", pool={"n": 1, "o": ["tuple", ["c", "c"]], "c": ["case", "z", 2, 2, "n"]}, builtin=["o"], expect="4 grounds")
doc("case-numbers-are-compared-as-numbers", "L106.1", {"d(p)": "x; x=of y a 9:z else w; y=case a 9 u; u=local p; z=local x.b0; w=lit n"}, {"n": 5}, decl=[("a", 10)])
doc("report-repeated-branch-number-apart", "L106.2 L91", {"d(p)": "x; x=of y a 1:z 0:u 1:v; y=local p; z=lit n; u=lit n; v=lit n"}, decl=A2, expect=report("admission", "duplicate-branch-number", occ("d", "x"), choice="a", position=2, alternative=1, count=2))
doc("two-grounds-a-number-out-of-range-covers-nothing", "L106.3 L106.2", {"d(p)": "x; x=of y a 0:z 2:u; y=local p; z=lit n; u=lit n"}, decl=A2, expect="2 grounds")
doc("two-grounds-an-analysis-in-a-rule-body", "L106.14 L98", {"d(p)": "x; x=local p", "f(q)": "y -> z; z=of w truth else v; w=local r0.y; v=lit n"}, profile="a3a-pair", expect="2 grounds")
doc("operand-in-the-first-rule-of-variables-is-an-analysis", "L112.3", {"d(p)": "x; x=call f y; y=local p", "f(q)": "a.0(y) -> u | y -> v; u=lit n; v=length s; s=of z truth else k; z=local r1.y; k=lit n"}, decl=A2, expect="analysis as operand")
doc("operand-call-of-an-analysis-is-no-analysis", "L112.6", {"d(p)": "x; x=add l i; l=lit n; i=call f y; y=local p", "f(q)": "x; x=of y truth else z; y=local q; z=lit n"})
doc("every-builtin-pool-label-resolves", "L11.16", builtin=["n", "absent"], expect=E)
doc("selection-has-no-fourth-part", "L11.13", edit=put(["selection"], ["d", "x", 1, 1]), expect=E)
doc("start-label-with-an-at@sign", "L11.18 L15.19", W=2, C=0)
doc("binary-two-digits-high-digit-is-one", "L13.2", pool={"n": ["natural", 2, "10"]}, expect=E)
doc("report-constructor-in-an-unselectable-rule", "L15.10 L28 L88", {"d(p)": "x; x=local p", "f(q)": "y -> z | y -> w; z=lit n; w=case a 5 v; v=lit n"}, decl=A2, expect=report("admission", "case-number-out-of-range", occ("f", "w", "constructor"), choice="a", alternative=5, count=2))
doc("report-shared-operand-is-one-site", "L15.12", {"d(p)": "x; x=compare y y; y=case a 5 v; v=local p"}, decl=A2, expect=report("admission", "case-number-out-of-range", occ("d", "y", "constructor"), choice="a", alternative=5, count=2))
doc("one-site-at-both-places-of-every-prim", "L15.5 L15.11 L15.12", {"d(p)": "x; x=tuple a b c; a=add y y; y=local p; b=sub z z; z=local p; c=compare w w; w=local p"}, W=200)
doc("empty-names-are-names-of-choices-and-labels", "L15.19", {"d(p)": "x; x=local p"}, {"": 1}, decl=[("", 1)], W=2, C=0)
doc("a3a-runs-its-twelve-forms", "L9.4 L9.7 L9.8 L100.1", {"d(p)": "x; x=tuple y g k; y=call f z; z=case a 0 w; w=local p; g=get t i; t=tuple t1; t1=lit n; i=sub i1 i1; i1=lit n; k=compare s1 s2; s1=add r r; r=lit n; s2=lit n", "f(q)": "x; x=let a b; a=local q; b=length c; c=local x"},
    {"c": ["case", "a", 2, 1, "n"], "n": 9}, decl=A2, profile="a3a-pair", W=200)
# ---- 5. Written after the first look at the faults of running ----
doc("add-with-exactly-its-price", "L51.2 L53.12", {"d(p)": "x; x=add y z; y=lit n; z=lit m"}, {"n": 2, "m": 3}, W=32, C=3)
doc("cut-of-construction-gives-the-work-back", "L53.10 L53.11 L51.3", {"d(p)": "x; x=add y z; y=lit n; z=lit m"}, {"n": 2, "m": 3}, W=32, C=0, sel=("d", "x", 1))
doc("names-of-tuples-with-the-same-parts-in-another-order", "L59.8", {"d(p)": "x; x=tuple a b; a=tuple a1 a2; a1=lit n; a2=lit m; b=tuple b1 b2; b1=lit m; b2=lit n"}, {"n": 1, "m": 2})
doc("a-head-tests-every-tag-below-the-first", "L69.4", {"d(p)": "x; x=call f y; y=local p", "f(q)": "a.0(b.0(a.1(u))) -> k | a.0(b.0(b.0(u))) -> l | a.0(b.0(a.0(u))) -> r; k=lit n; l=lit n; r=local r2.u"},
    {"o": ["case", "a", 2, 0, "i"], "i": ["case", "b", 2, 0, "j"], "j": ["case", "a", 2, 0, "k"], "k": 9, "n": 1}, decl=AB)
doc("coverage-asks-for-any-head-of-variables", "L126.3", {"d(p)": "x; x=local p", "f(q)": "y -> z | a.0(y) -> w; z=lit n; w=lit n"}, decl=A2, W=2, C=0)
doc("stop-before-quote-comes-before-the-refusal", "L122.2", {"d(p)": "x; x=tuple y; y=local p"}, stop=(["d", "x", 1], "before-quote"), W=2, C=0)
doc("report-position-in-declarations-written-as-an-object", "L110.6 L11.12 L106.13", edit=put(["declarations"], {"z": 1, "option": 2}), expect=report("admission", "built-in-choice-redeclared", dict(kind="declaration", declaration_position=1), choice="option"))
doc("cut-of-work-and-construction-in-compare-names-work", "L51.1", {"d(p)": "x; x=compare y z; y=lit n; z=lit m"}, {"n": 2, "m": 3}, W=5, C=0, sel=("d", "x", 1))
doc("another-choice-over-the-empty-tuple-is-not-none", "L49.10 L59.3 L13.6", {"d(p)": "x; x=tuple a b c; a=length a1; a1=lit z; b=lit z; c=case a 0 c1; c1=tuple"}, {"n": 1, "z": ["case", "a", 2, 0, "e"], **T0}, decl=A2)
doc("stop-hold-at-the-entry", "L120.5 L120.7 L122.5", stop=(["d", "entry", 1], "hold"))
doc("stop-hold-at-a-read", "L120.7 L122.5", stop=(["d", "x", 1], "hold"))
doc("a-none-from-a-bare-none-names-its-own-analysis", "L65.4 L65.5", {"d(p)": "x; x=tuple y; y=of z truth else w; z=of u truth else v; u=local p; v=lit n; w=lit n"})
doc("records-write-every-character-but-two-literally", "L110.4 L110.5", {"d(p)": "x; x=local p"}, {"q é e\u0301 \x7f /": ["case", "é \x7f\u2028", 1, 0, "n"], "n": 1}, decl=[("é \x7f\u2028", 1)], W=2, C=0)
# ---- 6. Written after the first look at the faults of compiled programs (no rules, so that a compiled program can run them today) ----
doc("a-balance-falls-from-three-digits-to-one", "L124.1 L110.4", {"d(p)": "x; x=case truth 1 y; y=local p"}, {"n": 2**99}, W=109, C=4)
doc("context-names-choices-in-byte-order", "L126.1 L110.3 L116.8", decl=[("b", 1), ("a", 2), ("Z", 0), ("é", 4)], W=2, C=0)
doc("three-grounds-a-repeated-number-out-of-range", "L106.2", {"d(p)": "x; x=of y a 2:u 2:v else w; y=local p; u=lit n; v=lit n; w=lit n"}, decl=A2, expect="3 grounds")
doc("two-grounds-two-analyses-in-one-definition", "L106.14", {"d(p)": "x; x=of y truth else z; y=of u truth else v; u=local p; v=lit n; z=lit n"}, profile="a3a-pair", expect="2 grounds")
doc("screen-leaves-out-an-uncalled-definition", "L112.1 L112.2", {"d(p)": "x; x=local p", "f(q)": "x; x=length y; y=of u truth else v; u=local q; v=lit n"}, W=2, C=0)
doc("a-self-call-that-is-no-jump", "L71.2 L71.4 L71.5 L67.1", {"d(p)": "x; x=call f y k; y=local p; k=lit n", "f(q,r)": "x; x=of y a 0:z else w; y=local q; z=tuple v; v=call f u s; u=local x.b0; s=local r; w=lit n"},
    {**{"c%d" % i: ["case", "a", 1, 0, "c%d" % (i - 1)] for i in range(6, 1, -1)}, "c1": ["case", "a", 1, 0, "n"], "n": 3}, decl=[("a", 1)], sel=("f", "z", 2))
doc("report-writes-names-literally", "L110.4 L77.4 L88", {"d(p)": "x; x=case é 0 y; y=local p"}, expect=report("admission", "undeclared-choice", occ("d", "x", "constructor"), choice="é", alternative=0))
doc("names-of-a-length-the-document-has", "L59.9 L36", {"d(p)": "x; x=tuple a b; a=length a1; a1=local p; b=length b1; b1=local p"}, {"t": ["tuple", ["two", "two"]], "two": 2})
doc("two-grounds-below-a-number-out-of-range", "L104.6 L104.5", pool={"o": ["case", "a", 2, 2, "c"], "c": ["case", "a", 2, 5, "n"], "n": 1}, decl=A2, expect="2 grounds")
doc("a-bare-none-argument-names-its-subjects-payment", "L65.3 L65.5 L65.10", {"d(p)": "x; x=call f a b; a=of a1 truth else a2; a1=local p; a2=lit n; b=lit n", "f(q,r)": "x; x=local q"})
# ---- 7. Written after the smallest set was first chosen: gaps that the frozen faults don't show ----
SCREEN = "u=local p; v=lit n"
doc("operand-of-compare-is-an-analysis", "L112.4", {"d(p)": "x; x=compare y z; y=of u truth else v; z=lit n; " + SCREEN}, expect="analysis as operand")
doc("second-operand-of-compare-is-an-analysis", "L112.4", {"d(p)": "x; x=compare z y; y=of u truth else v; z=lit n; " + SCREEN}, expect="analysis as operand")
doc("first-operand-of-add-is-an-analysis", "L112.4", {"d(p)": "x; x=add y z; y=of u truth else v; z=lit n; " + SCREEN}, expect="analysis as operand")
doc("tuple-of-get-is-an-analysis", "L112.4", {"d(p)": "x; x=get y z; y=of u truth else v; z=lit n; " + SCREEN}, expect="analysis as operand")
doc("index-of-get-is-an-analysis", "L112.4", {"d(p)": "x; x=get z y; y=of u truth else v; z=lit n; " + SCREEN}, expect="analysis as operand")
doc("contents-that-differ-in-one-point", "L13.4", pool={"n": 1, "wide": 2**33 + 1, "wider": 2**64 + 1, "high": 2**33, "zero": 0, "e": ["tuple", []], "t": ["tuple", ["n"]], "tt": ["tuple", ["n", "n"]], "tz": ["tuple", ["n", "zero"]], "zt": ["tuple", ["zero", "n"]],
    "a": ["case", "a", 2, 0, "n"], "b": ["case", "b", 2, 0, "n"], "count": ["case", "a", 3, 0, "n"], "number": ["case", "a", 2, 1, "n"], "payload": ["case", "a", 2, 0, "zero"]}, W=2, C=0)
def main():
    import model
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with open(out / "predictions.jsonl", "w", encoding="utf-8") as f:
        for d in DOCS.values():
            (out / (d["name"] + ".json")).write_bytes(d["raw"])
            p = dict(ending=d["expect"]) if isinstance(d["expect"], str) else dict(ending="report", result=d["expect"]) if d["expect"] else model.predict(json.loads(d["raw"]))
            f.write(json.dumps(dict(name=d["name"], predicted=p, today=d["today"], observer=d["observer"], tests=d["tests"]), ensure_ascii=False) + "\n")
    print(len(DOCS), "documents")
if __name__ == "__main__": main()
