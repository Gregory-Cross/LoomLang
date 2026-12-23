"""Every way to refuse an E3 document that this review found on the pages, each with a small real start, run with both observers.
Row: id, pages, what, how 0231 covers it (case = a desk case; row = named only in a row of FREEZE.md or SYMBOLIC-OBLIGATIONS.md; LACKS), expected kind, start.
The expected kind comes from the pages (EXPECTED.md). Prints one line per run and a list of the disagreements.
usage: python3 -B ways.py [--starts FILE]"""
import copy, json, sys
from common import *
W = []
def way(i, page, what, cover, want, doc, **kw): W.append((i, page, what, cover, want, doc, kw))
def d(root=None, sites=None, defs=None, **over):
    x = base(**over)
    if sites: x["program"]["definitions"]["d"] = {"parameters": ["x"], "root": root or "n", "sites": sites}
    if defs: x["program"]["definitions"].update(defs)
    return x
def put(x, path, v):
    x = copy.deepcopy(x); o = x
    for k in path[:-1]: o = o[k]
    if v is DEL: del o[path[-1]]
    else: o[path[-1]] = v
    return x
DEL = object(); DOC, ONE, SEV, B14, OK = "document", "pre-entry", "several", "B14", "admitted"
B = base(); T = enc(B).decode(); L = ["local", "d.x"]
RULE = lambda pats, body="b", s=None, ps=("a",): {"f": {"parameters": list(ps), "rules": [{"patterns": pats, "body": body}], "sites": s or {"b": ["literal", "v"]}}}
# --- A transport
way("A01", "PI:10", "byte count not canonical (0N)", "row C02/S01", DOC, None, argv=lambda b: ["B/S", "O", "program-stdin", "0" + str(len(b))])
way("A02", "PI:10", "byte count above 8,000,000", "row S01", DOC, None, argv=lambda b: ["B/S", "O", "program-stdin", "8000001"])
way("A03", "PI:10", "fewer bytes than stated", "row S01", DOC, None, argv=lambda b: ["B/S", "O", "program-stdin", str(len(b) + 1)])
way("A04", "PI:10", "more bytes than stated", "row S01", DOC, None, argv=lambda b: ["B/S", "O", "program-stdin", str(len(b) - 1)])
way("A05", "PI:6", "odd number of hex digits", "LACKS", DOC, None, argv=lambda b: ["B/S", "O", "program", b.hex()[:-1]])
way("A06", "PI:6", "a character that is no hex digit", "LACKS", DOC, None, argv=lambda b: ["B/S", "O", "program", "zz" + b.hex()])
way("A07", "PI:6", "hex argument with an underscore: 'a_' before the document", "LACKS", DOC, None, argv=lambda b: ["B/S", "O", "program", "a_" + b.hex()])
way("A08", "PI:12", "observer is neither of the two", "LACKS", DOC, None, argv=lambda b: ["B/S", "other", "program-stdin", str(len(b))])
way("A09", "PI:12,114 ED:11", "purchase key is not batch/start", "row C02", DOC, None, argv=lambda b: ["B/T", "O", "program-stdin", str(len(b))])
way("A10", "PI:10 ED:11", "empty document", "row S01", DOC, None, raw=b"")
way("A11", "PI:6,7", "a word other than program / program-stdin", "LACKS", DOC, None, argv=lambda b: ["B/S", "O", "programme", b.hex()])
# --- B reader
r = lambda s: dict(raw=s if isinstance(s, bytes) else s.encode())
way("B01", "PI:18", "byte string is not UTF-8", "row S01 (scalar validity)", DOC, None, **r(T.replace('"P"', '"P\xff"').encode("latin-1")))
way("B02", "PI:18", "surrogate in UTF-8 form", "row S01 (scalar validity)", DOC, None, **r(T.encode().replace(b'"P"', b'"\xed\xa0\x80"')))
way("B03", "PI:18", "byte under 0x20 in a string", "LACKS", DOC, None, **r(T.replace('"P"', '"P\n"')))
way("B04", "PI:18", "escape sequence", "LACKS", DOC, None, **r(T.replace('"P"', '"\\u0050"')))
way("B05", "PI:18", "numeral with a leading zero", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":0400')))
way("B06", "PI:18", "numeral with a sign", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":-1')))
way("B07", "PI:18", "numeral with a fraction", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":4.0')))
way("B08", "PI:18", "numeral with an exponent", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":4e2')))
way("B09", "PI:18", "the word true", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":true')))
way("B10", "PI:18", "opener 65", "row S01 (nesting)", DOC, None, **r("[" * 65 + "]" * 65))
way("B11", "PI:18", "a member name written twice", "LACKS", DOC, None, **r(T.replace('"W":400', '"W":400,"W":400')))
way("B12", "PI:68", "missing colon", "row S01 (incomplete data)", DOC, None, **r(T.replace('"W":400', '"W"400')))
way("B13", "PI:68", "trailing input", "row S01", DOC, None, **r(T + "0"))
way("B14r", "PI:68", "input ends too soon", "row S01", DOC, None, **r(T[:-1]))
way("B15", "PI:68", "comma before a closer", "row S01 (incomplete data)", DOC, None, **r(T.replace('"C":400}', '"C":400,}')))
way("B16", "PI:18", "byte order mark before the document", "LACKS", DOC, None, **r(b"\xef\xbb\xbf" + T.encode()))
# --- C shape
for n, p, at in (("C01a", "ED:11", ["z"]), ("C01b", "ED:11", ["context", "z"]), ("C01c", "ED:11", ["context", "descriptors", "z"]), ("C01d", "ED:11", ["grant", "z"]),
                 ("C01e", "ED:11", ["program", "z"]), ("C01f", "ED:11", ["program", "definitions", "d", "z"])):
    way(n, p, "unlisted member " + ".".join(at), "case P07" if n == "C01d" else "row C03", DOC, put(B, at, 1))
x = d(defs=RULE([["var", "y"]])); x["program"]["definitions"]["f"]["rules"][0]["z"] = 1
way("C01g", "ED:11", "unlisted member of a rule", "row C03", DOC, x)
for k in ("conditions", "result_check"): way("C05" + k[0], "ED:11 PI:18", k + " in a definition", "row C03", DOC, put(B, ["program", "definitions", "d", k], []))
for at in (["batch"], ["start"], ["context"], ["pool"], ["admissions"], ["offered"], ["declarations"], ["program"], ["selection"], ["builtin_pool"], ["grant"],
           ["context", "admission"], ["context", "admission_map"], ["context", "build"], ["context", "descriptors"], ["context", "export"], ["context", "program"], ["context", "schedule"], ["context", "scope"],
           ["context", "descriptors", "canonical"], ["context", "descriptors", "hash"], ["program", "entry"], ["program", "definitions"], ["program", "definitions", "d", "parameters"], ["program", "definitions", "d", "sites"]):
    way("C02:" + ".".join(at), "ED:11 PI:18", "member absent: " + ".".join(at), "case P01" if at == ["builtin_pool"] else "row C03/S07", DOC, put(B, at, DEL), **({"key": "B/S"}))
for k, v in (("fixture_key", "B/S@1"), ("statement", None), ("result_maps", {}), ("admission_mode", "program-choice-roots"), ("rule_mode", "guard-free-first-match"), ("guard_mode", "supplied-membership"), ("reading", "metered")):
    way("C04:" + k, "ED:11 PI:114", "member present: " + k, "case P02" if k == "rule_mode" else "row C03", DOC, put(B, [k], v))
way("C03a", "PI:25", "a context label that is no string", "LACKS", DOC, put(B, ["context", "build"], 7))
way("C03b", "ED:11", "grant W that is null", "LACKS", DOC, put(B, ["grant", "W"], None))
way("C03c", "ED:11", "grant that is null", "LACKS", DOC, put(B, ["grant"], None))
way("C06a", "ED:11", "export other than b", "case P03", DOC, put(B, ["context", "export"], "c"))
way("C06b", "ED:11", "scope other than serial-root", "case P04", DOC, put(B, ["context", "scope"], "s"))
way("C07a", "ED:11", "no offered handle", "case P05", DOC, put(B, ["offered"], []))
way("C07b", "ED:11", "two offered handles", "row C05", DOC, put(put(B, ["offered"], ["h", "g"]), ["admissions"], {"h": "v", "g": "v"}))
way("C07c", "ED:11", "one handle offered twice", "row C05", DOC, put(B, ["offered"], ["h", "h"]))
way("C08a", "ED:11", "entry with two parameters", "case P06", DOC, put(B, ["program", "definitions", "d", "parameters"], ["x", "y"]))
way("C08b", "ED:11", "entry without a parameter", "row C05", DOC, put(d(sites={"n": ["literal", "v"]}), ["program", "definitions", "d", "parameters"], []))
x = base(); x["program"] = {"entry": "f", "definitions": RULE([["var", "y"]])}; x["selection"] = ["f", "entry", 1]
way("C09", "PI:128 ED:11", "entry by rules", "row C05", DOC, x)
way("C10", "ED:15", "entry names no definition", "row C05 (entry)", DOC, put(B, ["program", "entry"], "e"))
way("C10b", "ED:15", "no definition at all", "row C05 (entry)", DOC, put(B, ["program", "definitions"], {}))
for n, v in (("a", ["d", "entry"]), ("b", ["d", "entry", 1, 1]), ("c", ["d", 1, 1]), ("d", ["d", "entry", "1"]), ("e", {})):
    way("C11" + n, "ED:11", "selection of a wrong form " + json.dumps(v), "row C13 ('after syntax')", DOC, put(B, ["selection"], v))
way("C13a", "ED:11", "builtin_pool that is no list", "LACKS", DOC, put(B, ["builtin_pool"], {}))
way("C13b", "ED:11", "builtin_pool label unknown", "row S02", DOC, put(B, ["builtin_pool"], ["w"]))
for n, form in (("a", ["for", "p", "q", "r"]), ("b", ["prim", "divmod", ["p", "p"]]), ("c", ["prim", "add", ["p"]]), ("d", ["add", "p", "p"]), ("e", ["local"]), ("f", []), ("g", "x")):
    way("C14" + n, "ED:11,15", "site of a wrong form " + json.dumps(form), "case P15" if n == "b" else "row C10", DOC, d(sites={"n": form, "p": L}))
x = put(B, ["program", "definitions", "d", "rules"], []); way("C15a", "ED:15 PI:33", "definition with root and rules", "LACKS", DOC, x)
way("C15b", "ED:15 PI:33", "definition with neither root nor rules", "LACKS", DOC, put(B, ["program", "definitions", "d", "root"], DEL))
way("C16", "ED:15", "else that is neither a site nor null", "row C10 ('allowed forms')", DOC, d(sites={"n": ["case_of", "s", "option", [], 0], "s": L}))
way("C17", "ED:15", "arm that is no pair", "row C10 ('allowed forms')", DOC, d(sites={"n": ["case_of", "s", "option", [[0]], "e"], "s": L, "e": ["literal", "v"]}))
way("C18", "PI:32", "declaration that is no pair of a name and a natural", "LACKS", DOC, put(B, ["declarations"], [["a", "2"]]))
way("C18b", "PI:32", "declarations null", "LACKS", DOC, put(B, ["declarations"], None))
# --- D pool
pool = lambda **k: put(B, ["pool"], dict({"v": 1}, **k))
way("D01a", "ED:13", "pool entry names an unknown label, off root", "row C06/S02", DOC, pool(t=["tuple", ["w"]]))
way("D01b", "ED:102", "admission to an unknown label", "row C14/S02", DOC, put(B, ["admissions"], {"h": "w"}))
way("D01c", "ED:13", "literal of an unknown label", "row S02", DOC, d(sites={"n": ["literal", "w"]}))
way("D01d", "ED:13", "an unused handle admitted to an unknown label", "row S02", DOC, put(B, ["admissions"], {"h": "v", "g": "w"}))
way("D02", "ED:13", "cycle in the pool, off root", "row C06/S02", DOC, pool(t=["tuple", ["t"]]))
way("D03a", "ED:13", "one natural under two labels", "row C06/S02", DOC, pool(w=1))
way("D03b", "ED:13", "one natural, once as digits in base two", "row C06/S02", DOC, pool(w=["natural", 1, "1"]))
way("D03c", "ED:13", "one tuple under two labels", "row C06/S02", DOC, pool(t=["tuple", []], u=["tuple", []]))
for n, e, wh in (("a", ["natural", 0, ""], "width zero"), ("b", ["natural", 3, "01"], "width differs from the digits"), ("c", ["natural", 2, "02"], "digit other than 0 and 1"), ("d", ["natural", 2, "10"], "high digit zero")):
    way("D04" + n, "ED:13", "binary natural: " + wh, "row S02 ('exact bit string')", DOC, pool(w=e))
way("D05", "ED:13", "pool entry of another form", "row C06", DOC, pool(w=["list", []]))
way("D06", "ED:15", "declared name with a printed mark", "case P08", DOC, put(B, ["declarations"], [["a,b", 1]]))
way("D06b", "ED:15", "the same, declarations as an object", "row C04", DOC, put(B, ["declarations"], {"a⟨": 1}))
# --- E definitions
f0 = lambda **k: {"f": dict({"parameters": ["a"], "root": "b", "sites": {"b": ["local", "f.a"]}}, **k)}
def ren(name): x = base(); x["program"]["definitions"][name] = {"parameters": ["a"], "root": "b", "sites": {"b": ["literal", "v"]}}; return x
way("E01a", "ED:15 PI:56", "empty definition name", "row C04", DOC, ren(""))
way("E01b", "ED:15 PI:56", "empty site name", "row C04", DOC, d(root="", sites={"": L}) | {} if False else put(B, ["program", "definitions", "d"], {"parameters": ["x"], "root": "", "sites": {"": L}}))
way("E01c", "ED:15 PI:56", "empty parameter name", "case P10", DOC, d(defs=f0(parameters=[""], sites={"b": ["literal", "v"]})))
way("E01d", "ED:15 PI:56", "empty pattern variable", "row C04", DOC, d(defs=RULE([["var", ""]])))
way("E02a", "PI:56", "dot in a definition name", "row C04", DOC, ren("a.b"))
way("E02b", "PI:56", "dot in a site name", "row C04", DOC, d(root="a.b", sites={"a.b": L}))
way("E02c", "PI:56", "dot in a parameter name", "row C04", DOC, d(defs=f0(parameters=["a.b"], sites={"b": ["literal", "v"]})))
way("E02d", "PI:56", "dot in a pattern variable", "row C04", DOC, d(defs=RULE([["var", "a.b"]])))
way("E03a", "ED:15", "site named entry", "row C04", DOC, d(root="entry", sites={"entry": L}))
way("E03b", "ED:15", "parameter named entry", "case P09", DOC, d(defs=f0(parameters=["entry"], sites={"b": ["literal", "v"]})))
way("E04", "ED:15", "a parameter twice, unread", "case P12", DOC, d(defs=f0(parameters=["a", "a"], sites={"b": ["literal", "v"]})))
way("E05", "PI:14", "parameter with the name of a site", "row C08", DOC, d(defs=f0(parameters=["b"], sites={"b": ["literal", "v"]})))
way("E06", "ED:15", "child names no site", "row S03", DOC, d(sites={"n": ["length", "z"]}))
way("E07", "ED:15", "root names no site", "row S03", DOC, d(root="z", sites={"n": L}))
way("E07b", "ED:15", "rule body names no site", "row S03", DOC, d(defs=RULE([["var", "y"]], body="z")))
way("E08a", "ED:15", "a site with two parents (get)", "row C09/S03", DOC, d(sites={"n": ["get", "p", "p"], "p": L}))
way("E08b", "ED:15", "a site with two parents (call)", "row C09/S03", DOC, d(sites={"n": ["call", "g", ["p", "p"]], "p": L}, defs={"g": {"parameters": ["a", "b"], "root": "c", "sites": {"c": ["literal", "v"]}}}))
way("E08c", "ED:15", "a cycle of sites", "row S03", DOC, d(sites={"n": ["length", "n"]}))
x = d(defs=RULE([["var", "y"]])); x["program"]["definitions"]["f"]["rules"] *= 2
way("E08d", "ED:15", "one body for two rules", "row C09/S03", DOC, x)
way("E09", "ED:15", "disconnected site", "row S03", DOC, d(sites={"n": L, "p": ["literal", "v"]}))
way("E10a", "ED:15", "local names no binder", "case P11", DOC, d(sites={"n": ["local", "d.y"]}))
way("E10b", "ED:15", "a let read in its own initializer", "row C08", DOC, d(sites={"n": ["let", "i", "b"], "i": ["local", "d.n"], "b": L}))
way("E10c", "ED:15", "an arm's binder read in the subject", "row C08", DOC, d(sites={"n": ["case_of", "s", "option", [], "e"], "s": ["local", "d.n.b0"], "e": L}))
way("E10d", "ED:15", "an arm's binder read in the else", "row C08", DOC, d(sites={"n": ["case_of", "s", "option", [[0, "p"]], "e"], "s": L, "p": ["literal", "v"], "e": ["local", "d.n.b0"]}))
way("E10e", "ED:15", "an arm's binder read in another arm", "row C08", DOC, d(sites={"n": ["case_of", "s", "option", [[0, "p"], [1, "q"]], None], "s": L, "p": ["literal", "v"], "q": ["local", "d.n.b0"]}))
way("E10f", "ED:15", "a parameter read in a ruled body", "case P14", DOC, d(defs=RULE([["var", "y"]], s={"b": ["local", "f.a"]})))
COL = {"r0": ["case_of", "s", "option", [[0, "p"]], "e"], "s": ["local", "f.r0.b0"], "p": ["local", "f.r0.b0"], "e": ["literal", "v"]}
way("E10g", "ED:15,106 PI:14,68", "one written name, two binders in scope (arm 0 at site r0, variable b0)", "row C08 ('unique resolution')", DOC, d(defs=RULE([["var", "b0"]], body="r0", s=COL)))
way("E11a", "ED:15", "call of no definition", "row S03 ('unresolved')", DOC, d(sites={"n": ["call", "f", ["p"]], "p": L}))
way("E11b", "ED:15", "wrong number of arguments", "case P13", DOC, d(sites={"n": ["call", "f", ["p", "q"]], "p": L, "q": ["literal", "v"]}, defs=f0()))
way("E11c", "ED:11,15", "call without arguments, matching arity", "row C10 ('positive')", DOC, d(sites={"n": ["call", "f", []]}, defs=f0(parameters=[], sites={"b": ["literal", "v"]})))
way("E12", "ED:15", "constructor pattern with two children", "row C11", DOC, d(defs=RULE([["con", "option", 0, [["var", "y"], ["var", "z"]]]])))
way("E13", "ED:15", "pattern of another form", "row C11", DOC, d(defs=RULE([["lit", "v"]])))
# --- F schedule
sch = lambda s, x=None: put(x or B, ["context", "schedule"], s)
tgt = lambda s, a="hold", c="c", x=None: sch({"selection": s, "after": a, "cause": c}, x)
way("F01", "ED:120 PI:137", "another schedule string", "LACKS", DOC, sch("other"))
way("F02a", "ED:120", "schedule with a further member", "row C21", DOC, sch({"selection": ["d", "n", 1], "after": "hold", "cause": "c", "z": 1}))
way("F02b", "ED:120", "schedule without cause", "row C21", DOC, sch({"selection": ["d", "n", 1], "after": "hold"}))
way("F03", "ED:120", "unknown after", "case P35", DOC, tgt(["d", "n", 1], "later"))
way("F04", "ED:120", "cause that is no string", "row C21", DOC, tgt(["d", "n", 1], c=1))
way("F05", "ED:120", "visit zero", "case P36", DOC, tgt(["d", "n", 0]))
way("F06a", "ED:120", "unknown definition", "row C21", DOC, tgt(["e", "n", 1]))
way("F06b", "ED:120", "unknown occurrence", "row C21", DOC, tgt(["d", "z", 1]))
LET = d(sites={"n": ["let", "i", "b"], "i": ["literal", "v"], "b": L})
way("F07a", "ED:120", "a let as target", "row C21", DOC, tgt(["d", "n", 1], x=LET))
way("F07b", "ED:120", "an analysis as target", "row C21", DOC, tgt(["d", "n", 1], x=d(sites={"n": ["case_of", "s", "option", [], "e"], "s": L, "e": ["literal", "v"]})))
way("F07c", "ED:120", "the entry of a definition that is not the top", "row C21", DOC, tgt(["f", "entry", 1], x=d(defs=f0())))
way("F09", "ED:75,120", "schedule fault beside one ground: document error", "row FREEZE, Precedence", DOC, tgt(["d", "n", 0], x=put(B, ["grant"], {})))
# --- G limits: labels t0..: t(k+1) = <tk,tk> gives 2^(k+1)-1 visits
def dag(k, leaf): p = {"v": 1, "t0": leaf}; [p.__setitem__(f"t{i+1}", ["tuple", [f"t{i}", f"t{i}"]]) for i in range(k)]; return p
way("G01", "ED:104 PI:68", "input walk above 100,000 visits", "row S05", DOC, put(put(B, ["pool"], dag(16, ["tuple", []])), ["admissions"], {"h": "t16"}))
def chain(n):
    p = {"v": 1, "t0": ["tuple", []]}; [p.__setitem__(f"t{i+1}", ["tuple", [f"t{i}"]]) for i in range(n - 1)]; return p
way("G02", "ED:104 PI:68", "reserved walk above 100,000 fresh labels", "row S05", DOC, put(put(B, ["pool"], chain(100001)), ["builtin_pool"], ["t100000"]))
way("G03", "ED:104 PI:68", "reserved grounds above 100,000", "row S05", DOC, put(put(B, ["pool"], dag(17, ["case", "a", 1, 0, "v"])), ["builtin_pool"], ["t17"]))
way("G01ok", "ED:104 PI:68", "65,535 visits: no limit", "row S05", OK, put(put(B, ["pool"], dag(15, ["tuple", []])), ["admissions"], {"h": "t15"}))
way("G02ok", "ED:104 PI:68", "100,000 reserved labels: no limit", "row S05", OK, put(put(B, ["pool"], chain(100000)), ["builtin_pool"], ["t99999"]))
def flat(n): return {"v": 1, "u": ["tuple", ["v"] * n]}
way("G01e", "PI:68", "exactly 100,000 input visits", "row S05", OK, put(put(B, ["pool"], flat(99999)), ["admissions"], {"h": "u"}))
way("G01f", "PI:68", "100,001 input visits", "row S05", DOC, put(put(B, ["pool"], flat(100000)), ["admissions"], {"h": "u"}))
# --- I B14
AN = {"s": L, "e": ["literal", "v"]}; CO = ["case_of", "s", "option", [], "e"]
for op in ("add", "sub", "compare"):
    way("I1" + op, "ED:112", f"analysis as left operand of {op}", "row C20 (cases only for length)", B14, d(sites=dict({"n": ["prim", op, ["a", "q"]], "a": CO, "q": ["literal", "v"]}, **AN)))
    way("I2" + op, "ED:112", f"analysis as right operand of {op}", "row C20 (cases only for length)", B14, d(sites=dict({"n": ["prim", op, ["q", "a"]], "a": CO, "q": ["literal", "v"]}, **AN)))
way("I3a", "ED:112", "analysis as subject of get", "row C20 (cases only for length)", B14, d(sites=dict({"n": ["get", "a", "q"], "a": CO, "q": ["literal", "v"]}, **AN)))
way("I3b", "ED:112", "analysis as index of get", "row C20 (cases only for length)", B14, d(sites=dict({"n": ["get", "q", "a"], "a": CO, "q": ["literal", "v"]}, **AN)))
way("I4", "ED:112", "analysis as operand of length", "case P37", B14, d(sites=dict({"n": ["length", "a"], "a": CO}, **AN)))
way("I5", "ED:112", "through two let bodies", "case P38 (one let)", B14, d(sites=dict({"n": ["length", "l"], "l": ["let", "i", "m"], "i": ["literal", "v"], "m": ["let", "j", "a"], "j": ["literal", "v"], "a": CO}, **AN)))
FA = {"f": {"parameters": ["a"], "root": "b", "sites": {"b": ["length", "c"], "c": ["case_of", "s", "option", [], "e"], "s": ["local", "f.a"], "e": ["literal", "v"]}}}
way("I6", "ED:112", "in a definition called from a branch no run selects", "row C20", B14, d(sites={"n": ["case_of", "s", "option", [[1, "p"]], "e"], "s": L, "p": ["call", "f", ["q"]], "q": ["local", "d.n.b0"], "e": ["literal", "v"]}, defs=FA))
way("I7", "ED:112", "in a definition nobody calls: no fault", "row C20", OK, d(defs=FA))
x = d(sites={"n": ["call", "f", ["p"]], "p": L}, defs={"f": {"parameters": ["a"], "rules": [{"patterns": [["var", "y"]], "body": "b"}, {"patterns": [["var", "z"]], "body": "k"}], "sites": {"b": ["literal", "v"], "k": ["length", "c"], "c": ["case_of", "s", "option", [], "e"], "s": ["local", "f.r1.z"], "e": ["literal", "v"]}}})
way("I8", "ED:112", "in a rule after the first all-variable head: no fault", "row C20", OK, x)
way("I9", "ED:112", "with W and C zero", "row C20", B14, d(sites=dict({"n": ["length", "a"], "a": CO}, **AN), grant={"W": 0, "C": 0}))
# --- accepted by the pages: a refusal here would be a disagreement
way("K01", "ED:15", "empty batch, start, handle, label, choice name", "case U06-U08, U21", OK, base(batch="", start="", pool={"": 1}, admissions={"": ""}, offered=[""], declarations=[["", 1]]))
way("K02", "ED:15", "two binders of one written name, not read", "no control", OK, d(defs=RULE([["var", "b0"]], body="r0", s=dict(COL, s=["literal", "v"], p=["literal", "v"]))))
way("K03", "ED:15", "pattern variable named entry", "no control", OK, d(defs=RULE([["var", "entry"]], s={"b": ["local", "f.r0.entry"]})))
way("K04", "ED:15", "definition without parameters, not called", "no control", OK, d(defs=f0(parameters=[], sites={"b": ["literal", "v"]})))
way("K05", "ED:15", "declarations as an object", "no control", OK, put(B, ["declarations"], {"a": 1}))
way("K06", "PI:18", "white space and a final LF around the document", "no control", OK, None, raw=b" \t\r\n" + T.encode() + b"\n")
way("K07", "ED:13", "a natural as digits in base two, width one, zero", "row C06", OK, pool(w=["natural", 1, "0"]))
way("K08", "ED:120", "schedule on a site of a definition nobody calls", "no control", OK, tgt(["f", "b", 1], x=d(defs=f0())))
way("K09", "PI:114", "one reserved label twice", "case U15", OK, put(B, ["builtin_pool"], ["v", "v"]))
def nest(k):
    p = ["var", "y"]
    for _ in range(k): p = ["con", "option", 1, [p]]
    return p
# corrected after the first run: I had counted one constructor too few (27 and 28); the evaluator was right
way("K10", "PI:18 (64 openers)", "28 nested constructors around a variable: the deepest head the reader takes", "row S01", OK, d(defs=RULE([nest(28)])))
way("K11", "PI:18 (64 openers)", "29 nested constructors around a variable: the reader limit meets a program", "row S01", DOC, d(defs=RULE([nest(29)])))
bad1 = put(put(B, ["pool"], {"v": 1, "b": ["case", "a", 1, 0, "v"], "u": ["tuple", ["b"] * 100000]}), ["builtin_pool"], ["u"])
way("G04", "PI:68", "100,000 reserved grounds and one offered: counted, not the walk error", "row S05", SEV, put(bad1, ["admissions"], {"h": "b"}))
way("G05", "PI:68", "the 100,001st reserved ground: walk error", "row S05", DOC, put(bad1, ["builtin_pool"], ["b", "u"]))
if __name__ == "__main__":
    bad, n, lines, said, starts = [], 0, [], {}, {}
    for i, page, what, cover, want, doc, kw in W:
        b = kw.get("raw", enc(doc) if doc is not None else T.encode())
        for obs in ("ordinary", "linked-exact"):
            if "argv" in kw: code, out, err = raw_run([obs if a == "O" else a for a in kw["argv"](b)], b); rows = [json.loads(z) for z in out.splitlines()]
            else: code, rows, err = run(doc, obs, raw=b, key=kw.get("key") or (None if doc else "B/S"))
            k = kind(code, rows, err); n += 1; hit = k == want
            if not hit: bad.append((i, obs, k, want))
            if obs == "ordinary": first = (code, k, len(rows), err)
            elif (code, k, err) != (first[0], first[1], first[3]): bad.append((i, "observers differ", k, first[1]))
        text = err.replace("program: ", "").replace("start document: ", "")
        if len(text) > 170: text = text[:90] + " ... " + text[-70:]
        lines.append(f"{i} | {page} | {what} | {cover} | exit {code} {k}{'' if hit else ' EXPECTED ' + want} | {text}")
        starts[i] = b.decode("utf-8", "backslashreplace") if len(b) < 3000 else f"({len(b)} bytes, built by ways.py)"
    print("\n".join(lines)); print("ways", len(W), "runs", n, "against expectation", bad)
    if "--starts" in sys.argv: json.dump(starts, open(sys.argv[-1], "w"), ensure_ascii=False, indent=1)
