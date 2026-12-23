"""The second list: every refusing message text in program.ml (document part and grounds), json_in.ml and driver.ml, and whether a run of
ways.py, byte_cases.py or a fuzz log of this review met it. Texts not met are printed for reading by hand. usage: python3 -B code_list.py FUZZLOG..."""
import re, subprocess, sys, json
from common import *
src = {n: open(f"{S}/ref/{n}", encoding="utf-8").read() for n in ("program.ml", "json_in.ml", "driver.ml")}
T = []
lit = r'"((?:[^"\\]|\\.)*)"'
for n, t in src.items():
    for m in re.finditer(lit, t):
        before = t[max(0, m.start() - 420):m.start()]
        call = re.search(r'\b(fail_at|fail|bad|argument_error|failwith|invalid_arg)\b(?:(?!\b(?:fail_at|fail|bad|argument_error|failwith|invalid_arg|let|then|else|in|with|if)\b|;|->).)*$', before.replace("let _loom", "LET _loom").replace(" in\n", " IN\n"), re.S)
        if call and re.search(r"[a-z]{3}", m[1]) and " " in m[1]: T.append((n, t.count("\n", 0, m.start()) + 1, call[1], m[1]))
met = []
for x in open("ways.log", encoding="utf-8"): met.append(x)
for f in sys.argv[1:]: met += open(f, encoding="utf-8")
text = "\n".join(met); hit = 0; miss = []
for n, l, c, s in T:
    parts = [p for p in re.split(r"%[sdSB]|%%", s.replace('\\"', '"')) if len(p.strip()) > 3]
    ok = bool(parts) and any(all(p.strip()[:40] in line for p in parts[:1]) for line in met)
    hit += ok
    if not ok: miss.append((n, l, c, s))
print("texts", len(T), "met", hit, "not met", len(miss))
for m in miss: print(*m[:3], m[3][:150], sep=" | ")
causes = sorted(set(re.findall(r'(?:located_only|report|fault|note|at|missing|located "[a-z]+") "([a-z]+(?:-[a-z]+)+)"', src["program.ml"])))
print("cause words in the ground code", len(causes), causes)
