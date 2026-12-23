"""The examples of the page, with the numbers that the page gives."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alive import Run


def start(defs, x, pool=None, declarations=(), L=None, W=10**9, C=10**9, entry="main", schedule="no-external-interruption"):
    pool = {"x": x, **(pool or {})}
    return {"batch": "alive", "start": "t", "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "pool": pool,
            "context": {"admission": "A", "admission_map": "M", "build": "B", "export": "b", "program": "P", "scope": "serial-root",
                        "schedule": schedule, "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-live"}},
            "declarations": list(declarations), "grant": {"W": W, "C": C, **({} if L is None else {"L": L})},
            "program": {"entry": entry, "definitions": defs}, "selection": [entry, "entry", 1]}


def plain(root, parameters=("x",), **sites): return {"parameters": list(parameters), "root": root, "sites": sites}


X = ["local", "main.x"]
G = plain("r", ("y",), r=["prim", "add", ["a", "b"]], a=["local", "g.y"], b=["literal", "one"])
option = ["case", "option", 2, 1]
PAGE = {
    "x": (start({"main": plain("r", r=X)}, 7), 1),
    "let": (start({"main": plain("r", r=["let", "t", "b"], t=["tuple", ["a", "c"]], a=X, c=X,
                                 b=["tuple", ["d", "e"]], d=["local", "main.r"], e=["local", "main.r"])}, 7), 7),
    "two calls": (start({"main": plain("r", r=["tuple", ["a", "b"]], a=["call", "g", ["c"]], b=["call", "g", ["d"]], c=X, d=X), "g": G}, 3, {"one": 1}), 10),
    "one site twice": (start({"main": plain("r", r=["prim", "add", ["a", "a"]], a=["call", "g", ["c"]], c=X), "g": G}, 3, {"one": 1}), 11),
    "rules": (start({"main": plain("r", r=["call", "go", ["a", "b"]], a=X, b=X),
                     "go": {"parameters": ["p", "q"], "rules": [
                         {"patterns": [["con", "option", 1, [["var", "v"]]], ["var", "w"]], "body": "j"},
                         {"patterns": [["var", "a"], ["var", "z"]], "body": "e"}],
                         "sites": {"j": ["call", "go", ["v", "t"]], "v": ["local", "go.r0.v"], "t": ["tuple", ["s"]],
                                   "s": ["local", "go.r0.v"], "e": ["local", "go.r1.z"]}}},
                    [*option, "m"], {"m": [*option, "n"], "n": 7}), 7),
    "length": (start({"main": plain("r", r=["length", "t"], t=["tuple", ["a"]], a=X)}, 7), 4),
}

if __name__ == "__main__":
    bad = 0
    for name, (doc, want) in PAGE.items():
        run = Run(doc).run()
        checks = ", ".join(f"{e['values'] + e['calls']}+{e['growth']}" for e in run.events if e["check"])
        less = Run(doc, want - 1).run().end
        ok = run.largest == want and less == {"stop": {"axis": "live"}} and Run(doc, want).run().end == run.end
        bad += not ok
        print("ok " if ok else "BAD", name, checks, run.largest)
    sys.exit(bad > 0)
