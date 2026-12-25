"""Finds the digits for program 17 by elimination: python3 find.py 110=1 011=1 101=1 > my-input.json
An equation has one digit for each unknown, = and a digit. The claim is `solution` if there is one, else `no solution`."""
import json, re, sys
rows = sys.argv[1:]
n = len(rows[0]) - 2 if rows else -1
if n < 0 or not all(re.fullmatch("[01]{%d}=[01]" % n, r) for r in rows):
    sys.exit(__doc__)
number = lambda s: int("0" + s[::-1], 2)       # the first digit is the lowest
digits = lambda a, k: "".join(str(a >> i & 1) for i in range(k))
lead = {}                                      # column -> (row, the equations that were added up into it)
claim = "solution"
for i, text in enumerate(rows):
    r, used = number(text.replace("=", "")), 1 << i
    for c, (s, u) in lead.items():
        if r >> c & 1:
            r ^= s; used ^= u
    left = r & (1 << n) - 1
    if not left:
        if r:                                  # nothing on the left, 1 on the right: these equations add up to 0 = 1
            claim = "no solution"; break
        continue
    c = left.bit_length() - 1
    for d, (s, u) in lead.items():
        if s >> c & 1:
            lead[d] = s ^ r, u ^ used
    lead[c] = r, used
found = digits(used, len(rows)) if claim == "no solution" else digits(sum((r >> n & 1) << c for c, (r, _) in lead.items()), n)
print(json.dumps({"data": {"question": {"unknowns": n, "equations": rows, "claim": claim}, "evidence": {"digits": found}}, "grant": {"W": 10000000, "C": 10000000}}, indent=1))
