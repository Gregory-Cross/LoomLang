"""Compare the worked examples of BYTE-CASES.md (byte-cases.json) with the evaluator: 26 report lines, 12 interruptions.

usage: python3 -B page_examples.py REPOSITORY EVALUATOR"""
import json, pathlib, subprocess, sys
b = json.loads((pathlib.Path(sys.argv[1]) / "compiler/m2/editions/E3/byte-cases.json").read_bytes().decode()); ok = bad = 0
def run(d, o):
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); r = subprocess.run([sys.argv[2], d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=30)
    return r.returncode, r.stdout.splitlines(True)
def check(name, a, e):
    global ok, bad
    if a == e: ok += 1
    else: bad += 1; print(name, "page", a, "evaluator", e)
for t in b["reports"]:
    code, lines = run(t["offer"], t["observer"]); n = t["offer"]["start"]
    check(n + " line", t["expected_line"].encode(), b"".join(lines)); check(n + " exit", t["exit"], code)
for t in b["interruptions"]:
    code, lines = run(t["offer"], t["observer"]); n = t["offer"]["start"]; e = next(json.loads(l) for l in lines if b'"HostStop"' in l and b'"private-event"' in l)
    check(n + " stop", t["terminal_stop"], e["terminal"]["stop"]); check(n + " keys", sorted(t["terminal_keys"]), sorted(e["terminal"])); check(n + " released", t["full_hold_released"], e["holds_released"][-1:] if t["full_hold_released"] and isinstance(t["full_hold_released"][0], list) else e["holds_released"])
    check(n + " matcher lines", t["rule_selection_lines"], sum(b'"rule-selection"' in l for l in lines)); check(n + " projection", t["expected_projection_line"].encode(), lines[-1])
print("equal", ok, "different", bad); sys.exit(bool(bad))
