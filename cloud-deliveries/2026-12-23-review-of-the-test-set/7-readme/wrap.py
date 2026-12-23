#!/usr/bin/env python3
"""PROGRAM for run.py: turns the runner's call into the call of mine.py (beside this file), and its answer into the runner's form."""
import os, subprocess, sys, tempfile
key, observer, form, size = sys.argv[1:]
raw = sys.stdin.buffer.read()
assert form == "program-stdin" and len(raw) == int(size)
with tempfile.NamedTemporaryFile(suffix=".json") as f:
    f.write(raw)
    f.flush()
    p = subprocess.run([sys.executable, "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mine.py"), "eval", f.name, "--observer", observer], capture_output=True)
if p.returncode == 7:
    said = p.stdout.decode().strip().removeprefix("NO: ")
    if os.environ.get("LOOM_FAULT") == "leaks":
        sys.stdout.write(said)
        said = p.stderr.decode()
    sys.stderr.write(said)
    sys.exit(2)
sys.stdout.buffer.write(p.stdout)
sys.stderr.buffer.write(p.stderr)
sys.exit(p.returncode)
