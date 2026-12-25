#!/usr/bin/env python3
"""Test alive.py on seven small runs whose numbers were worked out by hand. usage: python3 docs/start/alive_test.py BUILD    (BUILD: see RUN.md)"""
import json, pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; EVALUATOR = pathlib.Path(sys.argv[1]).resolve() / "evaluator"; bad = []
# the sum at each step that asks for something, under the draft; then the peaks if a last call lets its caller go: always, and always but for the first
HAND = {"1-share": ([1, 7, 10, 13], 13, 13), "2-sum": ([1, 3, 5, 4, 7, 9, 8, 11, 13, 8, 6], 11, 13), "3-pass-on": ([1, 3, 5, 6, 8, 8, 7, 9, 9, 14, 17], 9, 11),
        "inner": ([1, 3, 5, 5], 5, 5), "outer": ([1, 3, 5, 7], 7, 7), "round": ([1, 3], 1, 3), "waits": ([1, 3] + list(range(5, 100, 2)), 97, 99)}
def check(ok, what): bad.append(what) if not ok else None
def tool(*a): p = subprocess.run([sys.executable, HERE / "alive.py", *map(str, a)], capture_output=True, text=True); return p.returncode, p.stdout, p.stderr
with tempfile.TemporaryDirectory() as tmp:
    records = {}
    for name, (sums, go, but) in HAND.items():
        start, rec = HERE / "alive" / f"{name}.json", pathlib.Path(tmp) / name; raw = start.read_bytes(); d = json.loads(raw)
        records[name] = subprocess.run([EVALUATOR, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, check=True).stdout; rec.write_bytes(records[name])
        _, table, _ = tool(start, rec, "--table", "--limit", max(sums) - 1)
        rows = [x.replace("<- peak", "").replace("refused or stopped", "").split() for x in table.split("\n")[1:] if x[:5].strip().isdigit()]; asked = [int(r[-1]) for r in rows if int(r[-2])]
        check(asked == sums, f"{name}: the sums are {asked}, by hand {sums}"); check(f"which needs {max(sums)}." in table, f"{name}: one less than the peak must stop it there")
        for option, want in (("go", go), ("go-not-first", but)): got = json.loads(tool(start, rec, "--json", "--last-call", option)[1])["peak"]; check(got == want, f"{name}, {option}: {got}, by hand {want}")
    for a, b in (("inner", "outer"), ("round", "waits")): check(records[a] == records[b], f"{a} and {b} must have the same record")
    lines = records["3-pass-on"].split(b"\n"); short = pathlib.Path(tmp) / "short"; short.write_bytes(b"\n".join(lines[:9] + lines[10:]))
    code, _, said = tool(HERE / "alive/3-pass-on.json", short, "--json"); check(code == 1 and "does not fit" in said, "a record without its line 10 must be refused")
    cut = pathlib.Path(tmp) / "cut"; cut.write_bytes(b"\n".join(lines[:-2]) + b"\n"); got = json.loads(tool(HERE / "alive/3-pass-on.json", cut, "--json")[1])["ending"]; check(got == "broken off", f"without its last line a record is broken off, not {got}")
    for name, rec in (("round", 3), ("waits", 99)): got = tool(HERE / f"alive/{name}.json", pathlib.Path(tmp) / name)[1]; check(f"Peak: {rec}," in got and "up to where it ended" in got and "holds for this start" in got, f"{name}: the answer must say that it holds for this start")
    code, _, said = tool(HERE / "alive/round.json"); check(code == 1 and "two files" in said, "one file alone must be answered with what is missing")
print("\n".join(bad) or f"{len(HAND)} runs as by hand"); sys.exit(1 if bad else 0)
