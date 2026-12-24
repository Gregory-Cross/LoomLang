#!/usr/bin/env python3
"""python3 warnings.py TREE FORTY WORK_NEW: every unit of three images, with the strict options of six compilers. Counts by option and one place for each."""
import collections, json, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
T, F, W = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:4]); W.mkdir(); sys.path.insert(0, str(T / "compiler/m2/machine")); import a1_bundle
G = "-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wsign-conversion -Wcast-align -Wcast-qual -Wstrict-prototypes -Wmissing-prototypes -Wpointer-arith -Wformat=2 -Wundef -Wdouble-promotion -Wvla -Wnull-dereference -Wwrite-strings -Wswitch-enum -Wfloat-equal -Wold-style-definition".split()
SETS = {"gcc-9": G + "-Wlogical-op -Wduplicated-cond -Wduplicated-branches -Wstrict-overflow=2 -Wstrict-aliasing=2 -Wcast-align=strict".split(),
        "clang-20": ["-Weverything", "-Wno-padded", "-Wno-unsafe-buffer-usage", "-Wno-pre-c11-compat"], "tcc": ["-Wall"]}
SETS["gcc-14"] = SETS["gcc-13"] = SETS["gcc-9"] + ["-Warith-conversion"]; SETS["clang-14"] = SETS["clang-18"] = SETS["clang-20"]
seen = collections.defaultdict(lambda: collections.defaultdict(set))
starts = {"sum-4": T / "docs/start/sum-4.json", "tree": F / "starts/shelf-08-prime-proof-tree-1.json", "all-funded": F / "starts/e4-all-funded.json"}
for s, p in starts.items():
    d = W / s; d.mkdir(); units, _ = a1_bundle.bundle(p.read_bytes(), "production", None, 0)
    for n, b in units.items(): (d / n).write_bytes(b)
    for c, o in SETS.items():
        for n in sorted(x for x in units if x.endswith(".c")):
            r = subprocess.run([c, "-std=c11", "-O2", *o, "-isystem", str(T / "compiler/m2/editions/E3/tests/linux"), "-c", n, "-o", "x.o"], cwd=d, capture_output=True, text=True)
            for m in re.finditer(r"(?m)^(\S+?):(\d+)(?::\d+)?: (warning|error): (.*?)(?: \[(-W[^\]]+)\])?$", r.stderr): seen[m[5] or m[3]][c].add((m[1], int(m[2]), m[4]))
            if r.returncode: print("FAILED", c, s, n, r.stderr[:200])
for k, by in sorted(seen.items()):
    print(k, {c: len(v) for c, v in by.items()})
    v = sorted(set().union(*by.values()))
    for x in v[:int(sys.argv[4]) if len(sys.argv) > 4 else 4]: print("    %s:%d: %s" % x)
