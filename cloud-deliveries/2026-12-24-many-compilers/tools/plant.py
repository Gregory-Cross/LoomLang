#!/usr/bin/env python3
"""python3 plant.py TREE EVALUATOR WORK: put one fault at a time into a copy of the patched files and say which kept tests see it."""
import concurrent.futures as cf, pathlib, shutil, subprocess, sys
T, EV, W = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:4]); L, H = "compiler/linux-compile.py", "compiler/linux/windows.h"
FAULTS = [("clang's return address forgotten", L, "(0 if column else 8)", "0"), ("a missing called function gets 1", L, "if lost := sorted(met - said.keys()): raise", "if lost := []: raise"),
    ("an unused function is asked for", L, "said.get(f, 1)", "said[f]"), ("a size that isn't fixed is taken", L, r"\tstatic$", r"\t\S+$"),
    ("the guard isn't looked for", L, "full = wrong is not None and", "full = False and"), ("a program's own cause counts as the guard", L, "not guarded(a, wrong - at, stop) and", ""),
    ("the guard is looked for in later lines", L, r'''s.held[i:].split(b"\n")[0])''', "s.held[i:])"), ("the stack limit stays low", L, "resource.setrlimit(resource.RLIMIT_STACK, (STACK, hard))", "pass"),
    ("a low hard limit is ignored", L, 'if 0 <= hard < STACK: sys.exit("The stack limit here is below 2 MiB (ulimit -Hs): the program could crash.")\n        resource', 'if hard >= STACK or hard < 0: resource'), ("a part of a block counts as all", H, "while (k && *sent<n)", "while (0)"),
    ("the place in the record forgets what was written", H, "(const char *)b+*sent", "(const char *)b"), ("clang is called gcc", L, 'if number("__clang_major__") else', "if 0 else")]
def one(i):
    name, path, old, new = FAULTS[i]; d = W / str(i); shutil.copytree(T, d, ignore=shutil.ignore_patterns(".git", "reference", "cloud-deliveries")); f = d / path; s = f.read_text()
    assert s.count(old) == 1, (name, s.count(old)); f.write_text(s.replace(old, new))
    p = subprocess.run([sys.executable, str(d / "compiler/linux_compile_test.py"), str(EV)], capture_output=True, text=True); shutil.rmtree(d)
    return name, [l[5:].split(" |")[0] for l in p.stdout.splitlines() if l.startswith("FAIL ")] or ([p.stderr.strip().splitlines()[-1]] if p.returncode else [])
W.mkdir()
with cf.ThreadPoolExecutor(3) as pool:
    for name, seen in pool.map(one, range(len(FAULTS))): print("SEEN " if seen else "MISSED", name, "|", "; ".join(seen))
