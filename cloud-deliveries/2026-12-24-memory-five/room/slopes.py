"""Reads the tables of measure.py (compiled programs, count.c) and gives bytes against the count of PAGE.md. usage: slopes.py PROBES.txt SHELF.txt"""
import re, sys
def rows(f):
    for l in open(f):
        m = re.match(r"(\S.*?)\s*SAME\s*\|\s+([\d ]+)\|\s+([\d ]+)$", l)
        if m: a, b = [list(map(int, x.split())) for x in m.groups()[1:]]; yield m[1], dict(M=a[4], values=b[1], stack=b[2], text=b[3], blocks=b[0])
P = {n: r for n, r in rows(sys.argv[1])}; most = [0, 0]
print("bytes per cell, from the growth between n = 100 and n = 400 (gcc -O0, Linux)\nprogram    count at 400   values   stack   record line   all but the line   all")
for k in sorted({n.rsplit("-", 1)[0] for n in P}):
    a, b = P[k + "-0100"], P[k + "-0400"]; d = b["M"] - a["M"]
    if d < 50: print(f"{k:<10}{b['M']:>12}   storage stays: {a['values']}, {a['stack']}, {a['text']} at 100 and {b['values']}, {b['stack']}, {b['text']} at 400"); continue
    s = [(b[x] - a[x]) / d for x in ("values", "stack", "text")]; most = [max(most[0], s[0] + s[1]), max(most[1], sum(s))]
    print(f"{k:<10}{b['M']:>12}{s[0]:>9.1f}{s[1]:>8.1f}{s[2]:>14.1f}{s[0] + s[1]:>19.1f}{sum(s):>6.1f}")
print(f"\nthe steepest: {most[0]:.0f} without the line, {most[1]:.0f} with it. The shelf, with those as the factor: what is left for the fixed part")
for n, r in rows(sys.argv[2]):
    own = r["values"] + r["stack"]; print(f"{n[:28]:<30}count {r['M']:>4}   values and stack {own:>6}   line {r['text']:>6}   fixed part needed {max(0, own - most[0] * r['M']):>6.0f} and {max(0, own + r['text'] - most[1] * r['M']):>6.0f}")
