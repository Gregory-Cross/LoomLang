#!/usr/bin/env python3
"""Each start of the page and its twin in the proposed written form: same answer, same price. python3 -B twins.py PATTERNS LOOMS LOOMTEXT.py linux-quickstart.py BUILD"""
import pathlib, subprocess, sys, tempfile
pat, looms, tool, quick, build = map(pathlib.Path, sys.argv[1:]); wrong = 0
def run(text):
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "s.json"; f.write_bytes(text)
        r = subprocess.run([sys.executable, "-B", quick, build, "run", f], capture_output=True, text=True, encoding="utf-8")
        return " ".join((r.stdout + r.stderr).splitlines()[:2])
for f in sorted(pat.glob("*.json")):
    t = subprocess.run([sys.executable, "-B", tool, "doc", looms / (f.stem + ".loom")], capture_output=True)
    if t.returncode: print("WRONG", f.stem, t.stderr.decode()); wrong += 1; continue
    a, b = run(f.read_bytes()), run(t.stdout); ok = a == b; wrong += not ok; print("same " if ok else "OTHER", f.stem, a if ok else (a, b))
sys.exit(bool(wrong))
