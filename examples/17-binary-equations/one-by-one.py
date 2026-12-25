"""The same question for edition 3, digit by digit: writes a start document. usage: python3 one-by-one.py INPUT.json START.json
A row is a chain of cases, one for each digit, and the rules of one-by-one.json take one digit off at each call."""
import json, pathlib, re, sys
if len(sys.argv) != 3: raise SystemExit(__doc__)
data = json.loads(pathlib.Path(sys.argv[1]).read_text())["data"]
program = json.loads(pathlib.Path(__file__).with_name("one-by-one.json").read_text())
if not all(re.fullmatch("[01]{%d}=[01]" % data["question"]["unknowns"], r) for r in data["question"]["equations"]): raise SystemExit("an equation has one digit for each unknown, = and a digit")
pool = program["pool"]; label = {json.dumps(v): k for k, v in pool.items()}
def put(v):
    k = json.dumps(v)
    if k not in label: label[k] = f"i{len(pool)}"; pool[label[k]] = v
    return label[k]
def chain(digits):
    c = put(["case", "bits", 3, 0, put(["tuple", []])])
    for d in reversed(digits): c = put(["case", "bits", 3, 1 + int(d), c])
    return c
rows = put(["case", "rows", 2, 0, put(["tuple", []])])
for r in reversed(data["question"]["equations"]): rows = put(["case", "rows", 2, 1, put(["tuple", [chain(r.replace("=", "")), rows]])])
claim = put(["case", "claim", 2, ["solution", "no solution"].index(data["question"]["claim"]), chain(data["evidence"]["digits"])])
start = {"batch": "rows", "start": "one-by-one", "context": {"admission": "A0", "admission_map": "M0", "build": "B0",
         "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
         "admissions": {"input": put(["tuple", [rows, claim]])}, "offered": ["input"], "grant": {"W": 10**7, "C": 10**7}, "selection": ["main", "s0", 1], **program}
pathlib.Path(sys.argv[2]).write_text(json.dumps(start, separators=(",", ":")))
