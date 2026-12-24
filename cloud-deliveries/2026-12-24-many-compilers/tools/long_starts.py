#!/usr/bin/env python3
"""python3 long_starts.py TREE FOLDER: the five long runs. Two loops of the start pages, one deep recursion, and two that reckon with long numbers."""
import json, pathlib, runpy, sys, tempfile
sys.set_int_max_str_digits(0); T, F = map(pathlib.Path, sys.argv[1:3]); (F / "starts").mkdir(parents=True, exist_ok=True)
HERE = pathlib.Path(__file__).resolve().parent
def start(name, pool, sites, args):
    base = json.loads((T / "docs/start/sum-4.json").read_bytes()); base["context"]["descriptors"]["profile"] = "a4-pair"
    loop = {"look": ["case_of", "test", "order", [[0, "again"]], "done"], "test": ["prim", "compare", ["i1", "n1"]], "i1": ["local", "walk.i"], "n1": ["local", "walk.n"], "done": ["local", "walk.x"],
            "again": ["call", "walk", ["next", "newx", "n2"]], "next": ["prim", "add", ["i2", "one"]], "i2": ["local", "walk.i"], "one": ["literal", "one"], "n2": ["local", "walk.n"], **sites}
    base.update(start=name, pool={"zero": 0, "one": 1, **pool}, admissions={"input": "n"}, grant={"W": 10**15, "C": 10**15}, program={"entry": "main", "definitions": {
        "main": {"parameters": ["n"], "root": "go", "sites": {"go": ["call", "walk", ["i0", "x0", "n0"]], "i0": ["literal", "zero"], "x0": ["literal", args], "n0": ["local", "main.n"]}},
        "walk": {"parameters": ["i", "x", "n"], "root": "look", "sites": loop}}})
    return json.dumps(base) + "\n"
out = {n: (T / "docs/start/loops" / (n + ".json")).read_text() for n in ("sum-2000", "equal-2000")}
with tempfile.TemporaryDirectory() as t:
    sys.argv = ["", t + "/d"]; runpy.run_path(str(HERE / "deep_starts.py")); out["deep-70-520"] = pathlib.Path(t, "d/starts/deep-70-520.json").read_text()
out["squares-mod-600-bits"] = start("squares", {"n": 400, "x": 7**200, "m": 2**600 - 95}, {"newx": ["get", "dm", "w"], "w": ["literal", "one"], "dm": ["prim", "divmod", ["sq", "m"]], "m": ["literal", "m"], "sq": ["prim", "mul", ["a", "b"]], "a": ["local", "walk.x"], "b": ["local", "walk.x"]}, "x")
out["factorial-900"] = start("factorial", {"n": 900}, {"newx": ["prim", "mul", ["a", "b"]], "a": ["local", "walk.x"], "b": ["prim", "add", ["i5", "o5"]], "i5": ["local", "walk.i"], "o5": ["literal", "one"]}, "one")
for n, s in out.items(): (F / "starts" / (n + ".json")).write_text(s)
(F / "PLAN.json").write_text(json.dumps([{"name": n} for n in out]))
