#!/usr/bin/env python3
"""Fifty-seven beginner mistakes, each one change away from an accepted start.
usage: python3 -I mistakes.py EVALUATOR   (writes one JSON line per run to stdout)"""
import copy, json, re, subprocess, sys
EV = sys.argv[1]
CTX = {"admission": "A0", "admission_map": "M1", "build": "B0",
       "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
       "export": "b", "program": "P1", "schedule": "no-external-interruption", "scope": "serial-root"}
# main(p) = case p of answer.yes(x) -> double(x) ; else 0          double(n) = n + n
BASE = {"admissions": {"h0": "y7"}, "batch": "NEW", "builtin_pool": [], "declarations": [["answer", 2]],
        "grant": {"W": 200, "C": 50}, "offered": ["h0"],
        "pool": {"e": ["tuple", []], "seven": 7, "zero": 0, "y7": ["case", "answer", 2, 1, "seven"]},
        "selection": ["main", "entry", 1], "start": "mine", "context": CTX,
        "program": {"entry": "main", "definitions": {
            "main": {"parameters": ["p"], "root": "look", "sites": {
                "look": ["case_of", "s", "answer", [[1, "dbl"]], "nought"],
                "s": ["local", "main.p"], "dbl": ["call", "double", ["x"]],
                "x": ["local", "main.look.b0"], "nought": ["literal", "zero"]}},
            "double": {"parameters": ["n"], "root": "sum", "sites": {
                "sum": ["prim", "add", ["l", "r"]], "l": ["local", "double.n"], "r": ["local", "double.n"]}}}}}

def run(doc, observer="ordinary", key=None, raw=None, stdin=None, hexed=None):
    data = raw if raw is not None else json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    key = key or doc["batch"] + "/" + doc["start"]
    if stdin is not None: args = [EV, key, observer, "program-stdin", stdin]
    else: args = [EV, key, observer, "program", hexed or data.hex()]
    p = subprocess.run(args, input=data if stdin is not None else b"", capture_output=True, timeout=20)
    rows = [json.loads(l) for l in p.stdout.splitlines()]
    last = [r for r in rows if r["kind"] in ("public-projection", "pre-entry")]
    end = [r.get("projection", r.get("report")) for r in last]
    for e in end:
        if isinstance(e, dict): e.pop("later_readable_state", None); e.pop("public_actions", None)
    return {"exit": p.returncode, "stderr": p.stderr.decode().strip(), "end": end}

def change(path, value):
    d = copy.deepcopy(BASE); at = d
    for k in path[:-1]: at = at[k]
    if value is DEL: del at[path[-1]]
    else: at[path[-1]] = value
    return d
DEL = object()
M, D = ("program", "definitions", "main"), ("program", "definitions", "double")
text = json.dumps(BASE, separators=(",", ":"))
CASES = [
 ("m01 missing site", dict(doc=change(M+("sites", "nought"), DEL))),
 ("m02 call with two arguments", dict(doc=change(M+("sites", "dbl"), ["call", "double", ["x", "nought"]]))),
 ("m03 unknown definition called", dict(doc=change(M+("sites", "dbl"), ["call", "duoble", ["x"]]))),
 ("m04 local without the definition's name", dict(doc=change(M+("sites", "s"), ["local", "p"]))),
 ("m05 branch binder by case number, not position", dict(doc=change(M+("sites", "x"), ["local", "main.look.b1"]))),
 ("m06 catalogue cycle", dict(doc=change(("pool", "y7"), ["case", "answer", 2, 1, "y7"]))),
 ("m07 site cycle", dict(doc=change(M+("sites", "nought"), ["tuple", ["look"]]))),
 ("m08 grant W a string", dict(doc=change(("grant", "W"), "200"))),
 ("m09 grant negative", dict(doc=change(("grant", "W"), -1))),
 ("m10 grant W left out", dict(doc=change(("grant", "W"), DEL))),
 ("m11 grant too small", dict(doc=change(("grant", "W"), 3))),
 ("m12 literal names no catalogue entry", dict(doc=change(M+("sites", "nought"), ["literal", "nil"]))),
 ("m13 literal written as a number", dict(doc=change(M+("sites", "nought"), ["literal", 0]))),
 ("m14 admission names no catalogue entry", dict(doc=change(("admissions", "h0"), "y8"))),
 ("m15 offered handle not admitted", dict(doc=change(("offered",), ["h1"]))),
 ("m16 unknown operation in prim", dict(doc=change(D+("sites", "sum"), ["prim", "mul", ["l", "r"]]))),
 ("m17 add without prim", dict(doc=change(D+("sites", "sum"), ["add", "l", "r"]))),
 ("m18 prim operands not in a list", dict(doc=change(D+("sites", "sum"), ["prim", "add", "l", "r"]))),
 ("m19 unknown node word", dict(doc=change(D+("sites", "sum"), ["plus", "l", "r"]))),
 ("m20 profile misspelt", dict(doc=change(("context", "descriptors", "profile"), "a3b_pair"))),
 ("m21 schedule misspelt", dict(doc=change(("context", "schedule"), "no-external-interuption"))),
 ("m22 member name misspelt", dict(doc={("offerd" if k == "offered" else k): v for k, v in BASE.items()})),
 ("m23 builtin_pool left out", dict(doc=change(("builtin_pool",), DEL))),
 ("m24 admission_mode added", dict(doc=change(("admission_mode",), "program-choice-roots"))),
 ("m25 choice not declared", dict(doc=change(("declarations",), []))),
 ("m26 case number out of range in the pool", dict(doc=change(("pool", "y7"), ["case", "answer", 2, 2, "seven"]))),
 ("m27 one value under two names", dict(doc=change(("pool", "naught"), 0))),
 ("m28 a site used twice", dict(doc=change(D+("sites", "sum"), ["tuple", ["l", "l"]]))),
 ("m29 a site nobody uses", dict(doc=change(M+("sites", "spare"), ["literal", "zero"]))),
 ("m30 tuple of numbers in the pool", dict(doc=change(("pool", "pair"), ["tuple", [1, 2]]))),
 ("m31 branch missing and no else", dict(doc=change(M+("sites", "look"), ["case_of", "s", "answer", [[1, "dbl"]], None]))),
 ("m32 option declared again", dict(doc=change(("declarations",), [["answer", 2], ["option", 2]]))),
 ("m33 selection of an unknown site, linked-exact", dict(doc=change(("selection",), ["main", "enter", 1]), observer="linked-exact")),
 ("m34 selection of the case_of, linked-exact", dict(doc=change(("selection",), ["main", "look", 1]), observer="linked-exact")),
 ("m35 selection without visit", dict(doc=change(("selection",), ["main", "entry"]))),
 ("m36 trailing comma", dict(doc=BASE, raw=text[:-1].encode()+b",}")),
 ("m37 duplicate key", dict(doc=BASE, raw=text.replace('"zero":0', '"zero":0,"zero":1').encode())),
 ("m38 single quotes", dict(doc=BASE, raw=text.replace('"', "'").encode())),
 ("m39 missing comma", dict(doc=BASE, raw=text.replace('"seven":7,', '"seven":7').encode())),
 ("m40 last brace forgotten", dict(doc=BASE, raw=text[:-1].encode())),
 ("m41 a comment", dict(doc=BASE, raw=b"// mine\n"+text.encode())),
 ("m42 byte-order mark", dict(doc=BASE, raw=b"\xef\xbb\xbf"+text.encode())),
 ("m43 leading zero", dict(doc=BASE, raw=text.replace('"W":200', '"W":0200').encode())),
 ("m44 decimal point", dict(doc=BASE, raw=text.replace('"W":200', '"W":200.0').encode())),
 ("m45 key differs from batch/start", dict(doc=BASE, key="NEW/mien")),
 ("m46 observer misspelt", dict(doc=BASE, observer="linked_exact")),
 ("m47 odd hex", dict(doc=BASE, hexed=text.encode().hex()[:-1])),
 ("m48 plain JSON in place of hex", dict(doc=BASE, hexed=text)),
 ("m49 byte count one short", dict(doc=BASE, stdin=str(len(text)-1))),
 ("m50 byte count one over", dict(doc=BASE, stdin=str(len(text)+1))),
 ("m51 two offered handles", dict(doc=change(("offered",), ["h0", "h0"]))),
 ("m52 entry misspelt", dict(doc=change(("program", "entry"), "mian"))),
 ("m53 root left out", dict(doc=change(M+("root",), DEL))),
 ("m54 export misspelt", dict(doc=change(("context", "export"), "main"))),
 ("m55 true in the document", dict(doc=change(("pool", "zero"), True))),
 ("m56 no parameter", dict(doc=change(M+("parameters",), []))),
 ("m57 choice misspelt in case_of", dict(doc=change(M+("sites", "look"), ["case_of", "s", "anser", [[1, "dbl"]], "nought"]))),
]
if __name__ == "__main__":
    for obs in ("ordinary", "linked-exact"):
        r = run(BASE, observer=obs); print(json.dumps({"case": "BASE "+obs, **r}, ensure_ascii=False))
        assert r["exit"] == 0 and r["end"][0]["result"] == 14
    for name, kw in CASES: print(json.dumps({"case": name, **run(**kw)}, ensure_ascii=False))
