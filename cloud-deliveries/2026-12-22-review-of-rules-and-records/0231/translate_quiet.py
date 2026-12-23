"""The first half of translate.py (made from it by hand), without the runs: the list of translated starts."""
import collections, json, sys
from common import *
D = json.load(open(DOT + "/DESK-CASES.json"))
RES = {r["id"]: r for r in json.load(open(DOT + "/DESK-RESULTS.json"))}
CROSS = {(r["id"], r["role"], r["observer"]): r for r in json.load(open(DOT + "/OBSERVER-CROSSCHECK.json"))}
notes = collections.defaultdict(list)
def pat(p):
    if p["op"] == "var": return ["var", p["name"]]
    return ["con", p["choice"], p["alt"], [pat(p["child"])] if p.get("child") else []]
def sites(n, out):
    op, i = n["op"], n["id"]
    def kid(c): sites(c, out); return c["id"]
    out[i] = None  # keeps the written order parent first
    if op == "local": v = ["local", n["binder"]]
    elif op == "literal": v = ["literal", n["label"]]
    elif op == "let": v = ["let", kid(n["init"]), kid(n["body"])]
    elif op == "call": v = ["call", n["target"], [kid(a) for a in n["args"]]]
    elif op == "tuple": v = ["tuple", [kid(a) for a in n["fields"]]]
    elif op == "case": v = ["case", n["choice"], n["alt"], kid(n["payload"])]
    elif op == "analysis": v = ["case_of", kid(n["subject"]), n["choice"], [[j, kid(b)] for j, b in n["branches"]], None if n["else"] is None else kid(n["else"])]
    elif op == "prim":
        l = kid(n["left"]); v = ["prim", n["operator"], [l, l if n.get("repeat") else kid(n["right"])]]
    elif op == "length": v = ["length", kid(n["subject"])]
    elif op == "get": v = ["get", kid(n["subject"]), kid(n["index"])]
    out[i] = v; return out
def start(m, ident):
    d = base(); c = d["context"]
    d["batch"], d["start"] = ("", "") if ident == "U21" else ("R0231", ident)
    c["descriptors"]["profile"], c["export"], c["scope"], c["schedule"] = m["route"], m["export"], m["scope"], m["schedule"]
    d["grant"], d["offered"], d["admissions"], d["declarations"], d["selection"] = m["grant"], m["offered"], m["admitted"], m["declarations"], m["selection"]
    if "reserved" in m: d["builtin_pool"] = m["reserved"]
    else: del d["builtin_pool"]
    if "rule_mode" in m: d["rule_mode"] = m["rule_mode"]
    d["pool"] = {}
    for k, v in m["catalogue"].items():
        if isinstance(v, dict): d["pool"]["unit"] = ["tuple", []]; d["pool"][k] = ["case", v["choice"], v["count"], 0, "unit"]
        else: d["pool"][k] = v
    defs = {}
    for f, x in m["definitions"].items():
        if "root" in x: defs[f] = {"parameters": x["params"], "root": x["root"]["id"], "sites": sites(x["root"], {})}
        else:
            s = {}
            for r in x["rules"]:
                got = sites(r["body"], {})
                if set(got) & set(s): notes[ident].append("two rule bodies share a site name")
                s.update(got)
            defs[f] = {"parameters": x["params"], "rules": [{"patterns": [pat(p) for p in r["patterns"]], "body": r["body"]["id"]} for r in x["rules"]], "sites": s}
    d["program"] = {"entry": m["entry"], "definitions": defs}
    return d
def locus(m, g):
    k, *a = g["locus"]; c = g["cause"]
    if k == "export": return {"kind": "export", "export": a[0]}
    if k == "selection": return {"kind": "selection", "selection": a[0]}
    if k == "handle": return {"kind": "handle", "admission_map": "M", "offered": m["offered"]}
    if k == "declaration": return {"kind": "declaration", "declaration_position": a[0]}
    if k == "input": return {"kind": "input", "handle": a[0], "reference": m["admitted"][a[0]]}
    if k == "constructor" or k == "occurrence": return {"kind": k, "definition": a[0], "occurrence": a[1]}
    if k == "definition": return {"kind": k, "definition": a[0]}
    if k == "rule-head": return dict({"kind": k, "definition": a[0], "rule": a[1]}, **({"parameter_position": a[2], "payload_depth": a[3]} if len(a) > 2 else {}))
    raise KeyError(k)
EXTRAS = {"built-in-choice-redeclared": "choice", "duplicate-choice-declaration": "choice", "choice-descriptor-outside-program": "alternative catalogue_reference choice count path",
          "undeclared-choice": "choice alternative", "undeclared-analysis-choice": "choice", "duplicate-branch-number": "choice position alternative count",
          "rule-head-arity": "expected observed", "duplicate-pattern-variable": "variable", "undeclared-pattern-choice": "choice", "missing-operation-row": "operation profile"}
MSG = {"desk-top-shape": ("builtin_pool", "rule_mode"), "export": ("/context/export",), "scope": ("/context/scope",), "offered-arity": ("one offered handle",), "plain-unary-entry": ("unary entry",),
       "grant-members": ("/grant/X",), "choice-spelling": ("mark of the printed form",), "parameter-spelling": ("parameter name",), "binder-unique-in-scope": ("unbound local",),
       "distinct-parameters": ("repeated parameter",), "positive-call-arity": ("argument count",), "primitive-spelling": ("unknown E3 primitive",), "schedule-contract": ("/context/schedule",)}
starts = [start(x[r], x["id"]) for x in D["pairs"] for r in ("good", "fault")] + [start(x["model"], x["id"]) for n in ("controls", "overlaps") for x in D[n]]
