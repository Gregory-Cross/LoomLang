"""The same question for edition 3, without long numbers: writes a start document. usage: python3 case-by-case.py INPUT.json START.json"""
import json, pathlib, sys
if len(sys.argv) != 3: raise SystemExit(__doc__)
data = json.loads(pathlib.Path(sys.argv[1]).read_text())["data"]
program = json.loads(pathlib.Path(__file__).with_name("case-by-case.json").read_text())
pool = program["pool"]; label = {json.dumps(v): k for k, v in pool.items()}
def put(v):
    v = ["tuple", [put(x) for x in v]] if type(v) is list else v
    k = json.dumps(v)
    if k not in label: label[k] = f"input{len(pool)}"; pool[label[k]] = v
    return label[k]
start = {"batch": "network", "start": "case-by-case", "context": {"admission": "A0", "admission_map": "M0", "build": "B0",
         "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
         "admissions": {"input": put(data)}, "offered": ["input"], "grant": {"W": 10**9, "C": 10**9}, "selection": ["main", "s0", 1], **program}
pathlib.Path(sys.argv[2]).write_text(json.dumps(start, separators=(",", ":")))
