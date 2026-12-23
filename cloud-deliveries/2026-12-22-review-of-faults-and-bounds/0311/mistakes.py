#!/usr/bin/env python3
"""Natural mistakes in the page's exercise. Usage: python3 mistakes.py TUTORIAL EVALUATOR LOCK SCRATCH
Runs the page's practice.py on each edit of hello.json and prints exit code and the last line shown."""
import pathlib, subprocess, sys
tut, ev, lock, scratch = sys.argv[1:]
T = pathlib.Path(tut); S = pathlib.Path(scratch); S.mkdir()
src = (T/"programs/hello.json").read_text(); ra = (T/"programs/list-add.json").read_text()
E = [("only W changed (the exercise)", src, '"W":2', '"W":1'),
 ("comma missing after the pool", src, '{"two":2},', '{"two":2}'),
 ("comma too many", src, '"C":0}', '"C":0,}'),
 ("start renamed", src, '"start": "hello"', '"start": "mine"'),
 ("offered name not in admissions", src, '["offer"]', '["ofer"]'),
 ("admissions names no pool value", src, '"offer":"two"', '"offer":"too"'),
 ("grant without C", src, ',"C":0}', '}'),
 ("grant as text", src, '"W":2', '"W":"2"'),
 ("grant negative", src, '"W":2', '"W":-2'),
 ("selection: wrong site", src, '["d","read",1]', '["d","raed",1]'),
 ("selection: visit 0", src, '["d","read",1]', '["d","read",0]'),
 ("selection: visit 2, never reached", src, '["d","read",1]', '["d","read",2]'),
 ("root names no site", src, '"root":"read"', '"root":"raed"'),
 ("x in place of d.x", src, '"d.x"', '"x"'),
 ("wrong profile", src, 'a3a-pair', 'a3a'),
 ("pool value 3 in place of 2", src, '"two":2', '"two":3'),
 ("list-add with 10 in place of 3, old grant", ra, '"three": 3', '"three": 10'),
 ("list-add, prim get (the author's own slip)", ra, '"get",\n            "xs0",\n            "ix0"', '"prim",\n "get",\n ["xs0","ix0"]'),
 ("rules under a3a-pair", (T/"programs/rules.json").read_text(), "a3b-pair", "a3a-pair")]
for i, (name, text, a, b) in enumerate(E):
    assert text.count(a) >= 1, name
    f = S/f"m{i}.json"; f.write_text(text.replace(a, b, 1))
    r = subprocess.run([sys.executable, "-B", str(T/"practice.py"), ev, str(f), "--lock", lock, "--out", str(S/f"o{i}")], capture_output=True, text=True, timeout=30)
    lines = (r.stdout + r.stderr).strip().splitlines()
    shown = lines[0] if r.returncode == 0 else lines[-1]
    print(f"{name}: exit {r.returncode}; {len(lines)} lines; {shown[:230]}")
    rec = S/f"o{i}/record.jsonl"
    if r.returncode and rec.exists() and rec.stat().st_size: print("      kept in record.jsonl, not shown:", rec.read_text()[:330].strip())
f = S/"m0.json"
r = subprocess.run([sys.executable, "-B", str(T/"practice.py"), ev, str(f), "--lock", lock, "--out", str(S/"o0")], capture_output=True, text=True)
print("same --out a second time:", "exit", r.returncode, ";", len(r.stderr.splitlines()), "lines;", r.stderr.strip().splitlines()[-1].replace(str(S), "SCRATCH"))
