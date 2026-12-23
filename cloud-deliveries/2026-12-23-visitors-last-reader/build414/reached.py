#!/usr/bin/env python3
"""A start that reaches List.find_index in the finished evaluator: with older price sets, a value of the pool that holds itself
is refused with its place, and find_index supplies the last number of the place.
usage: python3 reached.py CLONE EVALUATOR     wanted: every place ends in /1/2"""
import json, pathlib, runpy, subprocess, sys
sys.dont_write_bytecode = True
r = runpy.run_path(str(pathlib.Path(sys.argv[1]) / "reference/ocaml/run.py")); bad = 0
for suite in ("b2", "b3", "b4", "b8", "b13", "b14"):
    name, observers, _, text = next(x for x in r["SUITES"][suite][0]({}) if x[2] == "program" and "pool" in json.loads(bytes.fromhex(x[3])))
    d = json.loads(bytes.fromhex(text)); k = next(iter(d["pool"])); d["pool"]["zz"] = ["tuple", [k, k, "zz"]]; b = json.dumps(d).encode()
    p = subprocess.run([sys.argv[2], name, observers[0], "program-stdin", str(len(b))], input=b, capture_output=True, text=False)
    said = p.stderr.decode().strip(); ok = p.returncode == 2 and said.endswith("zz holds itself at /pool/zz/1/2"); bad += not ok; print("ok " if ok else "NOT", suite, said[:120])
sys.exit(bad > 0)
