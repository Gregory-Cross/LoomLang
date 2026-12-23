"""probes.py EVALUATOR : single starts that decide a sentence of the page"""
import copy, json, subprocess, sys
D = {"admissions": {"h": "x"}, "batch": "R", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
     "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": [], "grant": {"C": 99, "W": 9999}, "offered": ["h"], "pool": {"x": 7, "y": 2},
     "program": {"definitions": {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["prim", "divmod", ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]}}}, "entry": "d"}, "selection": ["d", "r", 1], "start": "s"}
def go(name, ch):
    d = copy.deepcopy(D); ch(d); b = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    r = subprocess.run([sys.argv[1], "R/s", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=30); L = r.stdout.splitlines()
    last = json.loads(L[-1]) if L else {}
    print("%-46s exit %d, %d lines, %s %s" % (name, r.returncode, len(L), json.dumps(last.get("projection", {k: v for k, v in last.items() if k == "report"}), ensure_ascii=False)[:150], r.stderr.decode()[:130].strip()))
def sites(d): return d["program"]["definitions"]["d"]["sites"]
hit = lambda s, a: lambda d: d["context"].update(schedule={"selection": s, "after": a, "cause": "c"})
go("7 divmod 2", lambda d: None)
go("label canonical is K1", lambda d: d["context"]["descriptors"].update(canonical="K1"))
go("top member divmod", lambda d: d.update(divmod=1))
go("divmod under a3b-pair", lambda d: d["context"]["descriptors"].update(profile="a3b-pair"))
go("stop at a visit that never comes", hit(["d", "r", 2], "hold"))
go("stop at visit 0", hit(["d", "r", 0], "hold"))
go("before-quote although the work would be refused", lambda d: (hit(["d", "r", 1], "before-quote")(d), d["grant"].update(W=3)))
go("hold although the work is refused", lambda d: (hit(["d", "r", 1], "hold")(d), d["grant"].update(W=4)))
go("analysis as a live operand", lambda d: sites(d).update(b=["case_of", "c", "order", [], "e"], c=["literal", "y"], e=["literal", "y"]))
def dead(d):
    d["program"]["definitions"]["u"] = {"parameters": ["q"], "root": "r", "sites": {"r": ["prim", "and", ["a", "b"]], "a": ["local", "u.q"], "b": ["case_of", "c", "order", [], "e"], "c": ["literal", "y"], "e": ["literal", "y"]}}
go("the same in a definition that nobody calls", dead)
def wide(op, y):
    def f(d): d["pool"]["y"] = y; d["pool"]["x"] = 1; d["grant"] = {"W": 10 ** 9, "C": 10 ** 9}; sites(d)["r"] = ["prim", op, ["a", "b"]]
    return f
go("1 shl 8000000, all paid", wide("shl", 8000000))
