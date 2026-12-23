"""Small checks. usage: python3 -B small_checks.py <bundles> <shim> <evaluator> <TEXT-FIXTURES.json> <scratch>
1 where native and reference streams differ, is it the depth stop? (needs run_units' cache: builds its own copy)  2 U+001C as a line end  3 longest line, most case labels."""
import sys, json, subprocess, re, os
from pathlib import Path
b, shim, ev, fx, tmp = map(Path, sys.argv[1:6]); tmp.mkdir(exist_ok=True)
for n in ("E3-derived-DC-ordinary", "batch-C-starts-DC3", "batch-C-starts-DC7", "SJ-starts-SJ4"):
    d = b / n; exe = tmp / "x"
    subprocess.run(["gcc", "-std=c11", "-D_GNU_SOURCE", "-I" + str(shim), *[str(d / (u + ".c")) for u in ("m1_nat", "m1_admission", "m1_runtime", "m1_records", "child", "live", "program")], "-o", str(exe)], check=True)
    fd = os.open("/dev/null", os.O_WRONLY)
    r = subprocess.run([str(exe)], input=(d / "ordinary.offer").read_bytes(), capture_output=True, env=dict(os.environ, LOOM_M1_READY=str(fd)), pass_fds=(fd,)).stdout.splitlines()
    raw = (d / "start.json").read_bytes(); s = json.loads(raw)
    e = subprocess.run([str(ev), s.get("fixture_key", s["batch"] + "/" + s["start"]) + ("/" + s["reading"] if "reading" in s else ""), "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True).stdout.splitlines()
    k = next(i for i, (x, y) in enumerate(zip(r, e)) if x != y)
    print(n, "native lines", len(r), "reference", len(e), "first difference at line", k + 1, "| 'stack guard' in the native line:", b"stack guard" in r[k])
t = json.loads(fx.read_text())["01-local"]; w = t.replace("goto stop;\n", "goto stop;\x1c", 1)
f = tmp / "w.c"; prefix = "#define LOOM_A1 1\n#define LOOM_A2 1\n#define A1_FILL 0\n#define A1_DEPTH 64\n#include \"a1.h\"\n"
for name, x in (("right text", t), ("U+001C for one line end", w)):
    f.write_text(prefix + x); r = subprocess.run(["gcc", "-std=c11", "-fsyntax-only", "-I" + str(shim), "-I" + str(b / "E2-mixed-LC1"), str(f)], capture_output=True, text=True)
    print(name, "| str.splitlines gives the same lines:", x.splitlines() == t.splitlines(), "| gcc:", "accepts" if not r.returncode else [l for l in r.stderr.splitlines() if "error" in l][0].split("error: ")[1])
line = (0, ""); cases = (0, "")
for p in b.glob("*/program.c"):
    x = p.read_text(); line = max(line, (max(map(len, x.split("\n"))), p.parent.name)); cases = max(cases, (x.count("\ncase ") // 2, p.parent.name))
print("longest line", line, "most case labels in one switch", cases)
