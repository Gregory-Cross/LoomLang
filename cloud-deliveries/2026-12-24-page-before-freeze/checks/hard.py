"""The expected answers of readers/A-expected.md, from the evaluator.   hard.py EVALUATOR"""
import json, subprocess, sys
def run(pool, body, W, C, before=(), stop=None):
    sites = {"n": body, "a": ["literal", "x"], "b": ["literal", "y"]}
    d = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": dict(pool, q=99999), "admissions": {"h": "q"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W + 3, "C": C}, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": sites}}}, "selection": ["d", "n", 1]}
    if stop: d["context"]["schedule"] = {"selection": ["d", "n", 1], "after": stop, "cause": "why"}
    b = json.dumps(d).encode(); r = subprocess.run([sys.argv[1], "B/s", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    ls = [json.loads(x) for x in r.stdout.splitlines()]; e = next(x for x in ls if x.get("occurrence") == "n"); return r.returncode, e, ls[-1]
def show(name, *a, **k):
    code, e, last = run(*a, **k); f = e["fragments"]; w = next((x["width_evidence"] for x in f if "width_evidence" in x), None)
    print(name, "exit", code, [x["phase"] for x in f], "requested", e["requested"], "deficits", e["deficits"], "ranges", [[(g["position"], g["first"], g["last"], g["sweep"]) for g in x["digit_ranges"]] for x in f if "digit_ranges" in x],
          "| S,D", w and (w["possible_widths"], w["deficit_image"], w["classification"], w["exact_width"], w["exact_deficit"], w["minimum"]), "| cert", next((x["work_certificate"]["available"], x["work_certificate"]["power"], x["work_certificate"]["width"]) for x in f if "work_certificate" in x) if any("work_certificate" in x for x in f) else None,
          "| slots", [x.get("slots") for x in f if x["phase"] == "Stage"], [x.get("reference") for x in f if x["phase"] == "Stage"], "holds", e["holds_reached"], e["holds_released"], "|", last["projection"])
p = lambda o: ["prim", o, ["a", "b"]]; N = 10**6
show("A1", dict(x=9, y=3), p("divmod"), N, N); show("A2", dict(x=5, y=9), p("divmod"), N, N); show("A4", dict(x=["tuple", []], y=0), p("divmod"), N, N)
show("A5", dict(x=1, y=5), p("shl"), 8, 100); show("A6", dict(x=1, y=5), p("shl"), 1, 6); show("A7", dict(x=0, y=2**100), p("shl"), 0, 0)
show("A8", dict(x=1, y=5), p("shr"), N, N); show("A9", dict(x=8, y=1), p("shr"), N, N); show("A10", dict(x=5), ["prim", "xor", ["a", "a"]], N, N) if 0 else None
show("A11", dict(x=8, y=7), p("and"), N, N); show("A12", dict(x=8, y=1), p("or"), N, N); show("A14", dict(x=2, y=3), p("mul"), 0, 0); show("A15", dict(x=1, y=0), p("mul"), 0, 1); show("A16", dict(x=2, y=3), p("mul"), 56, 2); show("A17", dict(x=2, y=3), p("mul"), 56, 2, stop="hold")
