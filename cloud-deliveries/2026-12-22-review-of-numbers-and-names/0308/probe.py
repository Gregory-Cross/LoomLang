"""A head whose third position decides: no start of the bank or of the own files has one. python3 -B probe.py REF [REF_WITH_FAULT_R5]"""
import json, subprocess, sys
D = {"batch": "R0308", "start": "third-position", "context": {"admission": "K0", "admission_map": "M0", "build": "H0", "descriptors": {"canonical": "E3", "hash": "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e", "profile": "a3b-pair"},
     "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {"v0": ["tuple", []], "v1": ["case", "option", 2, 0, "v0"], "n5": 5, "n6": 6}, "admissions": {"h": "n5"}, "offered": ["h"],
     "grant": {"W": 11, "C": 2}, "declarations": [["c", 2]], "program": {"entry": "main", "definitions": {
        "f": {"parameters": ["a", "b", "c"], "sites": {"r0": ["local", "f.r0.z"], "r1": ["local", "f.r1.x"]}, "rules": [
            {"patterns": [["var", "x"], ["var", "y"], ["con", "c", 0, [["var", "z"]]]], "body": "r0"}, {"patterns": [["var", "x"], ["var", "y"], ["var", "z"]], "body": "r1"}]},
        "main": {"parameters": ["p"], "sites": {"s0": ["call", "f", ["s1", "s2", "s3"]], "s1": ["local", "main.p"], "s2": ["local", "main.p"], "s3": ["case", "c", 1, "s4"], "s4": ["literal", "n6"]}, "root": "s0"}}},
     "selection": ["main", "entry", 1], "builtin_pool": ["v0", "v1"]}
for ref in sys.argv[1:]:
    b = json.dumps(D, separators=(",", ":")).encode(); p = subprocess.run([ref, "R0308/third-position", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    R = [json.loads(l) for l in p.stdout.splitlines()]; m = next(r for r in R if r.get("transition") == "rule-selection"); last = [r for r in R if r["kind"] == "private-event"][-1]
    print("exit", p.returncode, R[-1].get("projection"), "paid", last["committed_pair"], "events", last["committed_prefix_after"], "chosen rule", m["selected"]["rule"],
          "rejected", [(x["rule"], x["failing_position"], x["failure"]["payload_depth"], x["failure"]["reason"], [y["binder"] for y in x["discarded_bindings"]]) for x in m["rejected"]])
