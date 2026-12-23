"""Runs the author's own mark.py (the script is the result) on the smallest programs of faults 1 and 2. Usage: run_mark.py FOLDER_WITH_mark.py"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import mark
P = {"let l = 0 in l": ("s0", {"s0": ["let", "s1", "s2"], "s1": ["literal", "zero"], "s2": ["local", "main.s0"]}),
     "let l = p in 0": ("s0", {"s0": ["let", "s1", "s2"], "s1": ["local", "main.p"], "s2": ["literal", "zero"]}),
     "case p of 0 => p; 1 => 0": ("s0", {"s0": ["case_of", "s1", "option", [[0, "s2"], [1, "s3"]], None], "s1": ["local", "main.p"], "s2": ["local", "main.p"], "s3": ["literal", "zero"]})}
for t, (r, s) in P.items():
    m = mark.Marks({"definitions": {"main": {"parameters": ["p"], "root": r, "sites": s}}}).run()
    print("main(p) =", t, "| JSON:", [(x["phase"], x["path"], x["names"]) for x in m.data()["marks"] if x["names"] and x["phase"] != "entry-live"])
