"""python3 -B answers.py PANEL.jsonl DUE.json: the endings against the answers that mine.py worked out, and a table."""
import json, sys
sys.set_int_max_str_digits(0); due = json.load(open(sys.argv[2])); wrong = 0
for l in open(sys.argv[1]):
    r = json.loads(l); d = due[r["id"]]; got = json.loads(r["evaluator"]["last"]); ok = r["verdict"] == "SAME" and got == json.loads(r["compiled"]["last"]) and (got in d if isinstance(d, list) else got == d); wrong += not ok
    if r["observer"] == "ordinary": print("| %s | %s | %s | %s | %s |" % (r["id"], "right" if ok else "WRONG", format(r["evaluator"]["bytes"], ","), format(r["evaluator"]["lines"], ","), r["evaluator"]["sha256"][:16]))
print("wrong answers or different streams, both observers:", wrong)
