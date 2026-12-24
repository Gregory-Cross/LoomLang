"""Plants faults in the changed evaluator, runtime and planner, one at a time, and asks who notices.
usage: plant.py TREE WORK HARNESS REPIN K/N    REPIN: tools/repin.py of claude/cloud-2026-12-23-evaluator-next. TREE: a clone with patch 1 and patch 2-after-1. HARNESS: `checks` of claude/cloud-2026-12-23-review-of-compiled-seven.
A fault in the evaluator is put to the set of edition 4 (large), one in the runtime to a4_set.py (compiled programs), one in the planner to plan_runs.py kept."""
import os, pathlib, re, shutil, subprocess, sys
tree, work, harness, repin = (pathlib.Path(p).resolve() for p in sys.argv[1:5]); k, n = map(int, sys.argv[5].split("/")); work.mkdir(parents=True, exist_ok=True)
ML, NAT, EVENT, PLAN = "reference/ocaml/src/program.ml", "compiler/m2/runtime/a4_nat.c", "compiler/m2/runtime/a4_event.h", "compiler/m2/development/plan_runs.py"
FAULTS = [
 ("the carry of a subtraction starts at 0", ML, "let carry = ref subtract and shifted", "let carry = ref 0 and shifted"),
 ("the remainder isn't corrected at the end", ML, "negative = buffer.(b)=1 and carry", "negative = false and carry"),
 ("the digit 0 of the divisor at place b isn't turned over", ML, "(digit lxor subtract) + !carry", "(if place<b then digit lxor subtract else 0) + !carry"),
 ("the price has one sweep too many", ML, "(Nat.of_int (b+bound)) [span; scale k (Nat.add span Nat.one)]", "(Nat.of_int (b+bound)) [span; span; scale k (Nat.add span Nat.one)]"),
 ("the kept digits of the quotient aren't paid in T", ML, "then 0 else k (* E4", "then 0 else 0*k (* E4"),
 ("the emission of a product keeps one column too few of a long result", ML, "for column = 0 to count - 1 do keep column store.(column) done", "for column = 0 to count - 1 do keep column (if column = 200 then 0 else store.(column)) done"),
 ("the runtime doesn't move the remainder down", NAT, "scratch[i]=(uint32_t)(((uint64_t)(i+1<N ? scratch[i+1] : 0)<<32|scratch[i])>>k);", "scratch[i]=(uint32_t)(((uint64_t)(i+1<N ? scratch[i+1] : 0)<<32|scratch[i])>>(k>30?0:k));"),
 ("the runtime charges a product for its columns twice", NAT, "gamma=a*b+2*R;", "gamma=2*a*b+2*R;"),
 ("the runtime shows the size pass's ranges in the Stage of a division", EVENT, "digit_ranges(l,e,1); P(\",\");", "digit_ranges(l,e,0); P(\",\");"),
 ("the planner leaves T without the store", PLAN, "(a + 2) + (b + 1)", "(b + 1) + (b + 1)")]
bad = 0
for i, (what, file, old, new) in enumerate(FAULTS):
    if i % n != k-1: continue
    at = work/f"t{i}"; shutil.rmtree(at, ignore_errors=True); shutil.copytree(tree, at, ignore=shutil.ignore_patterns(".git"))
    p = at/file; t = p.read_bytes().decode(); assert t.count(old) == 1, (what, t.count(old)); p.write_bytes(t.replace(old, new).encode())
    go = lambda *a, **e: subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True, env={**os.environ, **{x: str(y) for x, y in e.items()}})
    if file == ML:
        out = work/f"e{i}"; shutil.rmtree(out, ignore_errors=True)
        go(repin, tree, at); b = go(at/"reference/ocaml/linux-quickstart.py", out, "build")       # new digests, else the build refuses the source
        if b.returncode: print(f"{i+1} NOT BUILT {what}: {(b.stdout+b.stderr)[-300:]}"); bad = 1; continue
        a = go(at/"compiler/m2/editions/E4/tests/run.py", "--set", "large", "--jobs", "2", "--cmd", f"{out}/evaluator {{key}} {{observer}} program-stdin {{bytes}}"); last = a.stdout.strip().splitlines()[-1]; seen = a.returncode != 0
    elif file == PLAN: a = go(p, "kept"); last = (a.stdout+a.stderr).strip().splitlines()[-1]; seen = a.returncode != 0
    else:
        a = go(harness/"on_linux.py", at/"compiler/m2/development/a4_set.py", work/f"o{i}", "--set", "small", LOOM_TREE=at, LOOM_EVALUATOR="none", LOOM_WORK=work/f"w{i}"); last = re.sub(r"\s+", " ", (a.stdout+a.stderr).strip())[-200:]; seen = a.returncode != 0
    print(f"{i+1} {'seen  ' if seen else 'MISSED'} {what}: {last[:230]}", flush=True); bad |= not seen
sys.exit(bad)
