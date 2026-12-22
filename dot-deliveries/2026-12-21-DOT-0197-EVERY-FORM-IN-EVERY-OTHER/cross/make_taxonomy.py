"""Enumerate the independently specified E3 roles; no evaluator dependency."""
import csv
import sys

forms = ("literal", "local", "let", "call-plain", "call-ruled", "tuple",
         "case", "analysis", "add", "sub", "compare", "get", "length")
slots = tuple((prim, side) for prim in ("add", "sub", "compare")
              for side in ("left", "right")) + (
    ("get", "tuple"), ("get", "index"), ("length", "subject"),
    ("let", "init"), ("let", "body"),
    ("call-plain", "arg-first"), ("call-plain", "arg-later"),
    ("call-plain", "body"),
    ("call-ruled", "arg-first"), ("call-ruled", "arg-later"),
    ("rule", "body"), ("tuple", "field-first"), ("tuple", "field-later"),
    ("case", "payload"), ("analysis", "subject"), ("analysis", "arm"),
    ("analysis", "else"),
)
count = {}
writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
writer.writerow(("profile", "outer", "role", "inner", "admissibility"))
for profile in ("a3a-pair", "a3b-pair"):
    for outer, slot in slots:
        for inner in forms:
            why = "PERMITTED"
            if profile == "a3a-pair" and outer in ("call-ruled", "rule", "analysis"):
                why = "OUTER-ROW-ABSENT"
            elif profile == "a3a-pair" and inner in ("call-ruled", "analysis"):
                why = "INNER-ROW-ABSENT"
            elif outer in ("add", "sub", "compare", "get", "length") and inner == "analysis":
                why = "B14-DIRECT-ANALYSIS"
            writer.writerow((profile, outer, slot, inner, why))
            key = (profile, why)
            count[key] = count.get(key, 0) + 1
assert count == {
    ("a3a-pair", "PERMITTED"): 187, ("a3a-pair", "OUTER-ROW-ABSENT"): 78,
    ("a3a-pair", "INNER-ROW-ABSENT"): 34, ("a3b-pair", "PERMITTED"): 290,
    ("a3b-pair", "B14-DIRECT-ANALYSIS"): 9,
}, count
print(count, file=sys.stderr)
