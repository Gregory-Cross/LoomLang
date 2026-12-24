#!/usr/bin/env python3
"""python3 deep_starts.py FOLDER: f(x) = 0 for x = 0, else 1 + f(x-1), with an arm that never runs. The arm has CELLS cells and so sets the size of a frame."""
import json, pathlib, sys
F = pathlib.Path(sys.argv[1]); (F / "starts").mkdir(parents=True); plan = []
for cells in (0, 70):
    for n in ([50, 63, 100] if not cells else [100, 250, 400, 520, 560, 700]):
        name = "deep-%d-%d" % (cells, n)
        sites = {"look": ["case_of", "test", "order", [[1, "stop"]] + ([[0, "big"]] if cells else []), "more"], "test": ["prim", "compare", ["x1", "z"]], "x1": ["local", "f.x"], "z": ["literal", "zero"],
                 "stop": ["literal", "zero"], "more": ["prim", "add", ["c", "o2"]], "o2": ["literal", "one"], "c": ["call", "f", ["m"]], "m": ["prim", "sub", ["x2", "o1"]], "x2": ["local", "f.x"], "o1": ["literal", "one"]}
        if cells: sites["big"] = ["tuple", ["b%d" % i for i in range(cells)]]; sites.update({"b%d" % i: ["literal", "one"] for i in range(cells)})
        d = {"admissions": {"h": "n"}, "batch": "DEEP", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
             "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": [], "grant": {"C": 10**9, "W": 10**9}, "offered": ["h"], "pool": {"zero": 0, "one": 1, "n": n},
             "program": {"entry": "main", "definitions": {"main": {"parameters": ["p"], "root": "r", "sites": {"q": ["local", "main.p"], "r": ["call", "f", ["q"]]}}, "f": {"parameters": ["x"], "root": "look", "sites": sites}}},
             "selection": ["main", "r", 1], "start": name}
        (F / "starts" / (name + ".json")).write_text(json.dumps(d, sort_keys=True, separators=(",", ":")) + "\n"); plan.append({"name": name})
(F / "PLAN.json").write_text(json.dumps(plan))
