"""The row shl.zero in the planner and in the tests of descriptor and page. usage: zero_py.py TREE"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1])/"compiler/m2/development"
def edit(f, *ps):
    t = (R/f).read_bytes().decode()
    for a, b in ps: assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    (R/f).write_bytes(t.encode())
minus = lambda m: "(%s, %s, %d," % (m[1], m[2], int(m[3])-1 if m[1] != "0" else max(1, int(m[2]).bit_length())+15)
t = (R/"plan_runs.py").read_bytes().decode(); a = t.index('    "shl": [('); b = t.index('    "shr": [(', a); t = t[:a]+re.sub(r"\((\d+), (\d+), (\d+),", minus, t[a:b])+t[b:]
for n, was, now in (("shl-45-6", 70, 69), ("shl-0-6", 55, 29), ("shl-1-9", 77, 76), ("shl-1-1", 35, 34)): assert t.count('"%s": (%d,' % (n, was)) == 1; t = t.replace('"%s": (%d,' % (n, was), '"%s": (%d,' % (n, now))
(R/"plan_runs.py").write_bytes(t.encode())
edit("plan_runs.py", ("            r = a + 2 ** b - 1\n            return a + b + r + 4 * bits(2 * (r + 2)) + b + 1 + r, a + y if x else 1, lambda: x << y\n", "            if not x:  # a row of its own: one digit is written, whatever the amount\n                return a + b + 1 + 4 * bits(2 * (1 + 2)) + 1, 1, 0\n            r = a + 2 ** b - 1\n            return a + b + r + 4 * bits(2 * (r + 2)) + b + r, a + y, lambda: x << y\n"))
edit("a4_descriptor.py", ('("shl.natural", "gamma", "b+R")', '("shl.natural", "gamma", "b+1+R"), ("shl.zero", "gamma", "2")'),
 ('row = op + (".natural" if op != "divmod" else', 'row = op + (".zero" if op == "shl" and x == 0 else ".natural" if op != "divmod" else'),
 ('                    if member == "p" and op == "shl":\n', '                    if member == "p" and op == "shl":  # its p comes from R\n'), ("dict(rows=9,", "dict(rows=10,"))
edit("a4_page.py", ('rows = [op + (".natural" if op != "divmod" else', 'rows = [op + (".zero" if op == "shl" and x == 0 else ".natural" if op != "divmod" else'), ('if name == "shl.natural":', 'if name[:3] == "shl":'))
