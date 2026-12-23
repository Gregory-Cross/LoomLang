"""All 178 documents and 178 neighbours of 0285 on the evaluator, both observers, against expectations written here from the edition.
python3 -B candidates.py REF FOLDER_OF_0285 [plant]"""
import json, re, sys
from collections import Counter
from common import *
REF, FOLDER, PLANT = sys.argv[1], sys.argv[2], sys.argv[3:]
# What the message must name, one pattern for each document error. Written from the fault, then matched with the evaluator's text.
S = "/program/definitions/d/sites"
FAULT = {
 "duplicate-member": "repeated member batch", "leading-zero": "noncanonical natural.*/pool/n", "fraction": "byte 251 .*/pool/n", "negative": "unexpected byte.*/pool/n",
 "exponent": "byte 251 .*/pool/n", "boolean": "unexpected byte.*/pool/n", "escape": "escape.*/batch", "control": "control byte.*/batch", "invalid-utf8": "invalid UTF-8.*/batch",
 "surrogate-utf8": "invalid UTF-8.*/batch", "missing-comma": "expected ',' or '}'.*/batch", "incomplete-json": "expected ',' or '}'.*/builtin_pool", "empty-file": "byte 0", "trailing-file-data": "trailing bytes",
 "excluded-reading": "/reading$", "excluded-statement": "/statement$", "excluded-unknown": "unknown member unknown",
 "missing-builtin_pool": "/builtin_pool$", "unknown-context": "unknown member z at /context/z", "missing-context-scope": "missing member scope", "unknown-descriptor": "unknown member z at /context/descriptors/z",
 "unknown-grant-member": "unknown member z at /grant/z", "unknown-program-member": "unknown member z at /program/z", "unknown-definition-member": "unknown member z at /program/definitions/d/z",
 "batch-type": "string at /batch", "context-type": "string at /context/program", "descriptor-type": "string at /context/descriptors/hash", "export": "export b only", "scope": "serial root scope only",
 "grant-type": "natural at /grant/W", "selection-shape": "3 elements, found 2 at /selection", "selection-visit-type": "natural at /selection/2", "offered-count": "one offered handle only at /offered",
 "admissions-shape": "string at /admissions/h", "reserved-shape": "array at /builtin_pool", "dangling-admission": "unknown pool reference z at /admissions/h", "dangling-reserved": "unknown reserved root z",
 "pool-shape": "object at /pool", "pool-entry": "unknown pool entry form at /pool/n", "binary-zero-width": "empty natural backing at /pool/n", "binary-length": "width differs.*/pool/n", "binary-digit": "binary digit at /pool/n",
 "binary-high-zero": "high zero at /pool/n", "offroot-reference": "unknown pool reference q at /pool/z", "offroot-cycle": "z holds itself", "duplicate-content": "two pool references hold one natural", "stored-case-shape": "natural at /pool/z/3",
 "declarations-container": "object or a list of pairs", "declaration-count": "natural at /declarations/a", "choice-name-mark": "mark of the printed form", "entry-missing": "unknown definition z at /program/entry",
 "entry-nullary": "unary entry.*/parameters", "definition-dot": 'definition name "."', "definition-empty": 'definition name ""', "both-root-rules": "either a root site or a list of rules", "neither-root-rules": "either a root site or a list of rules",
 "param-empty": 'parameter name ""', "param-a.b": 'parameter name "a.b"', "param-entry": 'parameter name "entry"', "duplicate-params-unused": "repeated parameter in f", "param-site-collision": 'parameter name "x"',
 "site-entry": 'site name "entry"', "site-empty": 'site name ""', "site-a.b": 'site name "a.b"', "bad-root": "unknown site d.z", "bad-child-reference": "unknown site d.z", "site-cycle": "d.x has two parents", "shared-tuple-site": "d.y has two parents",
 "disconnected-site": "unreachable site in d at .*/y", "unresolved-local": "unbound local d.q at d.x", "let-own-initializer": "unbound local d.x at d.i", "missing-literal": "literal outside the pool at d.x", "unknown-call-target": "unknown definition z",
 "nullary-call": "argument count at d.x", "nonmatching-arity": "argument count at d.x", "unknown-node": "unknown site form at " + S + "/x", "loop": "unknown site form at " + S + "/x", "divmod": "unknown E3 primitive", "old-add": "unknown site form",
 "wrong-node-arity": "2 elements, found 1 at " + S + "/x", "too-many-pattern-children": "more than one subpattern", "pattern-name-dot": 'pattern variable name "a.b"', "analysis-subject-binder": "unbound local d.x.b0 at d.s",
 "ruled-parameter-hidden": "unbound local f.q at f.x", "schedule-unknown": "no priced event at d.z", "schedule-visit-zero": "scheduled visit is positive", "schedule-phase": "expected before-quote, hold or commit", "schedule-cause": "string at /context/schedule/cause",
 "schedule-structural": "no priced event at d.x", "double-18": "unbound local d.q", "double-19": "no priced event at d.z", "double-20": "unknown pool reference z at /admissions/m"}
for k in ("admission_mode", "rule_mode", "guard_mode", "fixture_key", "result_maps"): FAULT["excluded-" + k] = "field outside a3a-pair at /" + k
for k in ("batch", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection"): FAULT["missing-" + k] = "missing member " + k + "( |$)"
# The one-ground reports: category, locus, extras, by hand from the table of E3-d.
sel = lambda *t: dict(kind="selection", selection=list(t))
at = lambda k, d, o: dict(kind=k, definition=d, occurrence=o)
X = dict(kind="export", export="b"); C = dict(alternative=0, catalogue_reference="c", choice="option", count=1, path=["c"]); D = dict(C, alternative=2, count=2)
inp, lit, blt = dict(kind="input", handle="h", reference="c"), dict(kind="literal", definition="d", occurrence="x", reference="c", site="d.x"), dict(kind="builtin", reference="c")
OUT, FAR = "choice-descriptor-outside-program", "root-case-number-out-of-range"
ONE = {"missing-grant-W": ("configuration", "missing-required-grant", X, {}), "missing-grant-C": ("configuration", "missing-required-grant", X, {}), "missing-grant-WC": ("configuration", "missing-required-grant", X, {}),
 "visit-zero": ("configuration", "visit-zero", sel("d", "entry", 0), {}), "unknown-occurrence": ("configuration", "unknown-occurrence", sel("d", "z", 1), {}), "unknown-definition": ("configuration", "unknown-occurrence", sel("z", "entry", 1), {}),
 "structural-selection": ("admission", "structural-selection", sel("d", "x", 1), {}), "nonentry-entry-selection": ("admission", "structural-selection", sel("f", "entry", 1), {}),
 "unadmitted-handle": ("admission", "unadmitted-handle", dict(kind="handle", admission_map="M", offered=["z"]), {}),
 "builtin-redeclared": ("admission", "built-in-choice-redeclared", dict(kind="declaration", declaration_position=0), dict(choice="option")), "duplicate-declaration": ("admission", "duplicate-choice-declaration", dict(kind="declaration", declaration_position=1), dict(choice="a")),
 "root-descriptor-offered": ("admission", OUT, inp, C), "root-descriptor-literal": ("admission", OUT, lit, C), "root-descriptor-builtin": ("admission", OUT, blt, C),
 "root-range-offered": ("admission", FAR, inp, D), "root-range-literal": ("admission", FAR, lit, D), "root-range-builtin": ("admission", FAR, blt, D),
 "root-missing-choice": ("admission", OUT, inp, dict(C, choice="z", count=2)), "written-unknown-choice": ("admission", "undeclared-choice", at("constructor", "d", "x"), dict(choice="z", alternative=0)),
 "written-case-range": ("admission", "case-number-out-of-range", at("constructor", "d", "x"), dict(choice="option", alternative=2, count=2)),
 "analysis-row": ("profile", "missing-operation-row", at("occurrence", "d", "x"), dict(operation="analysis", profile="a3a-pair")), "rule-row": ("profile", "missing-operation-row", dict(kind="definition", definition="f"), dict(operation="rule-selection", profile="a3a-pair")),
 "zero-count-constructor": ("admission", "case-number-out-of-range", at("constructor", "d", "x"), dict(choice="a", alternative=0, count=0)),
 "nested-fault-below-valid-wrapper": ("admission", FAR, dict(kind="input", handle="h", reference="wrap"), dict(D, path=["wrap", "c"])),
 "zero-count-analysis-covered": ("profile", "missing-operation-row", at("occurrence", "d", "x"), dict(operation="analysis", profile="a3a-pair"))}
def record(observer, category, cause, locus, extras):
    return dict(batch="B", start="S", observer=observer, kind="pre-entry", report=dict(category=category, cause=cause, detail=cause, phase="pre-entry", subject=dict(kind="program", program="P"), locus=locus, **extras))
THREE = {"double-05", "double-15", "double-16"}
# The admitted ones. Default: entry and one read, both (1,0), value 1. The empty tuple costs (1,1). The sum needs work 24 and 5 are left.
RUN = {"present-zero-grant": dict(ending="stop work", result=None, paid=[0, 0], records=2), "repeat-primitive-position": dict(ending="stop work", result=None, paid=[3, 0], records=5),
       "empty-tuple-construction": dict(ending="return", result="⟨⟩", paid=[2, 1], records=3)}
if "message" in PLANT: FAULT["param-entry"] = 'parameter name "Entry"'
if "locus" in PLANT: ONE["root-range-literal"] = ("admission", FAR, dict(lit, site="d.y"), D)
if "number" in PLANT: THREE.discard("double-16")
if "run" in PLANT: RUN["empty-tuple-construction"] = dict(RUN["empty-tuple-construction"], paid=[2, 0])
def expected(r, observer):
    n, stated = r["name"], r["expected"][0]
    if n in FAULT: return "document", FAULT[n]
    if n in ONE: return "report", record(observer, *ONE[n])
    if stated == "multiple": return "count", 3 if n in THREE else 2
    return "run", RUN.get(n, dict(ending="return", result=1, paid=[2, 0], records=3))
def agrees(want, got):
    return want[0] == got[0] and (bool(re.search(want[1], got[1], re.S)) if want[0] == "document" else want[1] == got[1])
kinds, bad, healthy, differs, far = Counter(), [], Counter(), [], []
for r in rows(FOLDER):
    b, h, o = bytes.fromhex(r["bad_hex"]), bytes.fromhex(r["healthy_hex"]), r["observer"]
    want, (code, out, err) = expected(r, o), evaluator(REF, b, o)
    got = answer(code, out, err)
    ok = agrees(want, got)
    if ok and got[0] == "report":  # also the bytes: sorted keys at every depth, compact, one LF
        ok = out == (json.dumps(want[1], sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    author = {"document-error": "document", "pre-entry": "report", "multiple": "count", "admitted": "run"}[r["expected"][0]]
    kinds[author + " -> " + got[0]] += 1
    if not ok or author != got[0] or author == "count" and len(r["expected"][1]) != got[1] or author == "report" and r["expected"][1] != [got[1]["report"]["cause"]]:
        bad.append((r["name"], r["at"], "want", want, "got", got, "author", r["expected"]))
    g = answer(*evaluator(REF, h, o)); healthy[g[0] + (" " + g[1]["ending"] if g[0] == "run" else "")] += 1
    if "neighbour" in PLANT and r["name"] == "scope": g = ("document", "planted")
    if g[0] != "run": bad.append((r["name"], "neighbour", g))
    p = answer(*evaluator(REF, b, other(o)))
    if (p[0], p[1] if p[0] != "report" else p[1]["report"]) != (got[0], got[1] if got[0] != "report" else got[1]["report"]):
        differs.append("  %-28s %s: %s %s | %s: %s %s" % (r["name"], o, got[0], got[1] if got[0] == "count" else got[1]["report"]["cause"] if got[0] == "report" else got[1]["ending"],
                       other(o), p[0], p[1] if p[0] == "count" else p[1]["report"]["cause"] if p[0] == "report" else p[1].get("ending") if p[0] == "run" else p[1]))
    try: c = list(changes(json.loads(b), json.loads(h)))
    except Exception: c = None
    if c is not None and len(c) > 1: far.append("  %-28s %d places: %s" % (r["name"], len(c), " ".join(c)))
print("author -> evaluator:", dict(kinds)); print("neighbours:", dict(healthy))
print("differences from my expectations or the author's answers:", len(bad))
for x in bad: print("  ", *x)
print("the other observer answers otherwise:", len(differs)); print("\n".join(differs))
print("neighbours that differ in more than one place:", len(far)); print("\n".join(far))
