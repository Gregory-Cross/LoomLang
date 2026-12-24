"""Documents that must be refused, and near ones that must run.   refused.py EVALUATOR SECOND.py"""
import copy, importlib.util, json, subprocess, sys
ev, second = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("second", second); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
def doc(pool=None, node=None, sites=None, profile="trial-integers", declarations=()):
    return {"batch": "R", "start": "r", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
      "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool or {"x": ["negative", 5], "y": 3}, "admissions": {"h": "x"}, "offered": ["h"],
      "grant": {"W": 500, "C": 50}, "declarations": list(declarations), "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n",
      "sites": sites or {"n": node or ["prim", "iadd", ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]}}}}, "selection": ["d", "n", 1], "builtin_pool": []}
one = {"a": ["local", "d.p"]}
cases = [  # name, document, exit, lines
 ("plain", doc(), 0, 4), ("binary spelling", doc({"x": ["negative", 3, "101"], "y": 3}), 0, 4), ("5 and -5 differ", doc({"x": ["negative", 5], "y": 5}), 0, 4),
 ("magnitude 0", doc({"x": ["negative", 0], "y": 3}), 2, 0), ("magnitude 0, binary", doc({"x": ["negative", 1, "0"], "y": 3}), 2, 0),
 ("wrong width", doc({"x": ["negative", 4, "101"], "y": 3}), 2, 0), ("high digit 0", doc({"x": ["negative", 3, "110"], "y": 3}), 2, 0), ("not a digit", doc({"x": ["negative", 3, "121"], "y": 3}), 2, 0),
 ("no magnitude", doc({"x": ["negative"], "y": 3}), 2, 0), ("magnitude a text", doc({"x": ["negative", "5"], "y": 3}), 2, 0), ("too long", doc({"x": ["negative", 3, "101", 0], "y": 3}), 2, 0),
 ("same value in two spellings", doc({"x": ["negative", 5], "z": ["negative", 3, "101"], "y": 3}), 2, 0),
 ("negative under a4-pair", doc(node=["prim", "add", ["a", "b"]], profile="a4-pair"), 2, 0),
 ("iadd under a4-pair", doc({"x": 5, "y": 3}, profile="a4-pair"), 2, 0), ("iadd under a3b-pair", doc({"x": 5, "y": 3}, profile="a3b-pair"), 2, 0),
 ("ineg under a4-pair", doc({"x": 5, "y": 3}, sites={**one, "n": ["prim", "ineg", ["a"]]}, profile="a4-pair"), 2, 0),
 ("ineg", doc(sites={**one, "n": ["prim", "ineg", ["a"]]}), 0, 3), ("ineg of two", doc(node=["prim", "ineg", ["a", "b"]]), 2, 0), ("ineg of none", doc(sites={"n": ["prim", "ineg", []]}), 2, 0),
 ("iadd of one", doc(sites={**one, "n": ["prim", "iadd", ["a"]]}), 2, 0), ("unknown operation", doc(node=["prim", "imod", ["a", "b"]]), 2, 0),
 ("one site twice", doc(sites={**one, "n": ["prim", "isub", ["a", "a"]]}), 0, 4),
 ("analysis below ineg", doc(sites={"n": ["prim", "ineg", ["c"]], "c": ["case_of", "a", "undefined", [[0, "b"]], None], "a": ["local", "d.p"], "b": ["literal", "y"]}), 2, 0),
 ("analysis below iadd", doc(sites={"n": ["prim", "iadd", ["c", "e"]], "c": ["case_of", "a", "undefined", [[0, "b"]], None], "a": ["local", "d.p"], "b": ["literal", "y"], "e": ["literal", "y"]}), 2, 0),
 ("undefined declared again", doc(declarations=[["undefined", 1]]), 0, 1), ("undefined declared under a4-pair", doc({"x": 5, "y": 3}, ["prim", "add", ["a", "b"]], profile="a4-pair", declarations=[["undefined", 1]]), 0, 4),
]
bad = 0
for name, d, code, lines in cases:
    for observer in ("ordinary", "linked-exact"):
        raw = json.dumps(d).encode(); p = subprocess.run([ev, "R/r", observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
        try: other = 0, "".join(x + "\n" for x in mod.run(copy.deepcopy(d), observer))
        except mod.Refused: other = 2, ""
        except mod.Incomplete: other = 3, ""
        got = p.returncode, p.stdout.decode()
        ok = got[0] == code and len(got[1].splitlines()) == lines or got[0] == code == 0 and lines != 1 and len(got[1].splitlines()) > 1
        same = got == other
        if d["context"]["descriptors"]["profile"] == "a3b-pair": same = True   # the second evaluator doesn't know it
        if not (ok and same): bad += 1; print("BAD", name, observer, got[0], len(got[1].splitlines()), "expected", code, lines, "| second", other[0], len(other[1].splitlines()), p.stderr.decode().strip()[:120])
print(f"{len(cases)} documents, two observers: {bad} wrong"); sys.exit(1 if bad else 0)
