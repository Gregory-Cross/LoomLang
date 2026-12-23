"""python3 -B second.py TESTS-FOLDER BASE     what a second person could compute from the records without an evaluator:
every `length` of a tuple with j fields asks for [BASE+bits(j), bits(j)], and the values formed in a run are named 1, 2, 3 ... in the order of the events that commit."""
import gzip, json, sys
from pathlib import Path
t, base = Path(sys.argv[1]), int(sys.argv[2]); n = bad = runs = formed = 0
for line in gzip.decompress((t/"records-decided.jsonl.gz").read_bytes()).decode().split("\n"):
    if not line: continue
    name, o, text = json.loads(line); k = 0; runs += 1
    for e in map(json.loads, filter(None, text.split("\n"))):
        if e.get("kind") != "private-event": continue
        fr = {f["phase"]: f for f in e["fragments"]}
        if e["event"] == "length" and fr.get("Quote") and fr["Quote"]["operand_headers"][0]["kind"] == "tuple":
            j = fr["Quote"]["operand_headers"][0]["arity"]; b = max(1, j.bit_length()); n += 1
            if e["requested"] != [base+b, b]: bad += 1; print("price", name, o, e["requested"], j) if bad < 6 else None
        if "commit" in e["terminal"]:
            for f in e["fragments"]:
                r = f.get("reference")
                if f["phase"] == "Stage" and isinstance(r, list) and r[0] == "formed" and e["event"] in ("tuple", "case", "add", "sub", "compare", "length"):
                    wrongkind = f.get("route") == "wrong-kind"
                    if not wrongkind:
                        k += 1; formed += 1
                        if r[1] != k: bad += 1; print("name", name, o, e["site"], r, k) if bad < 6 else None
print(runs, "records,", n, "lengths,", formed, "formed values,", bad, "wrong")
