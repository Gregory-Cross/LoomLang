#!/usr/bin/env python3
"""Print a record as a table and check its sums. It does not check that a price or a result is right."""
import json, sys
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)   # numbers of any size
if len(sys.argv) != 2: sys.exit("usage: python3 read_record.py RECORD.jsonl")
try: lines = [json.loads(x) for x in open(sys.argv[1], encoding="utf-8")]
except (OSError, ValueError) as e: sys.exit(f"cannot read the record: {e}")
left, paid, wrong = None, [0, 0], []
print(f"{'line':>4}  {'step':<12} {'site':<16} {'paid':>10} {'left':>14}")
for n, x in enumerate(lines, 1):
    if "settled" not in x: continue                       # a line that pays nothing and holds no balance
    before, debit, after = x["balances_before"], x["event_debit"], x["settled"]
    if left is None: left = x["initial"]
    paid = [p + d for p, d in zip(paid, debit)]
    if before != left: wrong.append(f"line {n}: starts from {before}, but {left} was left")
    if after != [b - d for b, d in zip(before, debit)]: wrong.append(f"line {n}: {before} minus {debit} is not {after}")
    if x["committed_pair"] != paid: wrong.append(f"line {n}: paid so far is {paid}, not {x['committed_pair']}")
    if debit not in ([0, 0], x["requested"]): wrong.append(f"line {n}: the price is {x['requested']}, but {debit} was paid")
    left = after
    print(f"{n:>4}  {x['event']:<12} {x['site']:<16} {str(debit):>10} {str(after):>14}")
if lines and lines[-1].get("kind") not in ("public-projection", "pre-entry"): wrong.append("the last line, with the ending, is missing")
print("last line:", json.dumps(lines[-1].get("projection", lines[-1]), ensure_ascii=False) if lines else "none")
if left is None: sys.exit("nothing to check: no line of this record holds a balance")
print("\n".join(wrong) if wrong else "The sums agree. Not checked: the prices, the result, and which program ran."); sys.exit(1 if wrong else 0)
