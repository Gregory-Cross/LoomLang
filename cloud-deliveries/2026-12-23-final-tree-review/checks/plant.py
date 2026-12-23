"""plant.py N : plants my fault N in a clone of the final tree, moves the digest pins where the fault is in pinned source, and runs the kept tests that could notice."""
import os, re, shutil, subprocess, sys, time, hashlib
from pathlib import Path
W = Path(os.environ["W"]); D = "compiler/m2/development/"; M = "compiler/m2/machine/"; R = "compiler/m2/runtime/"; I = "compiler/m2/integration/"; P = "reference/ocaml/src/program.ml"
F = [  # patch, what, file, old, new
 (1, "a division pays one step less", P, "List.fold_left Nat.add (Nat.of_int (2*b+3))", "List.fold_left Nat.add (Nat.of_int (2*b+2))"),
 (1, "a right shift by an amount of just bits(a) digits counts as wide", P, "let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in", "let wide = Nat.compare (n b) (Nat.bits (n a)) >= 0 in"),
 (1, "the limit of 8,000,000 digits is ten times as high", P, "let digits_bound = 8_000_000", "let digits_bound = 80_000_000"),
 (2, "the estimate of a quotient digit is never corrected before the subtraction", R + "a4_nat.c", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", "(void)f; (void)third; (void)r;"),
 (2, "the borrow of the work that is left is lost between words", R + "a4_event.h", "borrow=n->limbs[i]<take;", "borrow=0;"),
 (2, "a left shift may have an analysis as its operand", M + "arms.py", '"divmod", "shl", "shr", "and", "or", "xor"}  # the last seven', '"divmod", "shr", "and", "or", "xor"}  # the last seven'),
 (3, "the runner of the set takes an incomplete run for a match", "compiler/m2/editions/E4/tests/run.py", 'if code < 0: return "incomplete", f"ended by signal {-code}"', 'if code < 0 or code == 3: return "match", ""'),
 (3, "plan_runs prices a product with 4p", D + "plan_runs.py", "return a + b + r + 8 * p + 2 * (a * b + r), bits(x * y), x * y", "return a + b + r + 4 * p + 2 * (a * b + r), bits(x * y), x * y"),
 (3, "a message about a limit names the site of the root", R + "a1.h", "a4_note(&(r)->first_limit,(k),(r)->im->nodes[i].site,", "a4_note(&(r)->first_limit,(k),(r)->im->nodes[1].site,"),
 (4, "the comparer counts one formation for a division", D + "stream_compare.py", "self.given += parts+1", "self.given += 1"),
 (4, "a row that stands twice in the table is taken", I + "p2_runs.py", "if len(same) != 1 or", "if not same or"),
 (4, "the verifier doesn't know xor", I + "p2_resolve.py", '"shl", "shr", "and", "or", "xor")', '"shl", "shr", "and", "or")'),
 (5, "the depth is computed without the margin", M + "a1_bundle.py", "room=STACK_RESERVE-STACK_MARGIN-PROBE_BOUNDARY", "room=STACK_RESERVE-PROBE_BOUNDARY"),
 (5, "the check of an image uses 64", M + "check_image.py", 'called, manifest["stack"]["D"])', "called)"),
 (5, "the tables have room for 64 calls only", M + "calls.py", "    chain = longest(weights, edges, depth)\n    terms", "    chain = longest(weights, edges)\n    terms"),
]
n = int(sys.argv[1]); patch, what, name, old, new = F[n - 1]
T = W / ("fault%d" % n)
if not T.exists(): subprocess.run(["git", "clone", "-q", str(W / "tree"), str(T)], check=True)
p = T / name; b = p.read_text(encoding="utf-8"); assert b.count(old) == 1, (name, b.count(old)); p.write_text(b.replace(old, new), encoding="utf-8")
env = dict(os.environ, LOOM_TREE=str(T), LOOM_EVALUATOR=str(W / "ev/new/evaluator"), LOOM_WORK=str(W / ("w/fault%d" % n))); os.makedirs(env["LOOM_WORK"] + "/objects", exist_ok=True); os.makedirs(env["LOOM_WORK"] + "/images", exist_ok=True)
seen, quiet = [], []
def run(label, *a):
    q = subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True, env=env, timeout=900)
    (seen if q.returncode else quiet).append(label)
if name == P:
    b = subprocess.run([sys.executable, "-B", str(W / "tools/build.py"), str(T), str(W / ("w/fault%d/ev" % n))], capture_output=True, text=True)  # without the pins, as somebody who moves them
    assert b.returncode == 0, b.stdout + b.stderr
    ev = W / ("w/fault%d/ev/evaluator" % n)
    for s in ("small", "large"): run("E4/tests/run.py " + s, T / "compiler/m2/editions/E4/tests/run.py", "--jobs", 1, "--set", s, "--cmd", "%s {key} {observer} program-stdin {bytes}" % ev)
else:
    for t in ("stream_compare_test", "choice_shapes", "call_shapes"): run(t, T / D / (t + ".py"))
    for t in ("trees", "kept", "random-e4"): run("plan_runs " + t, T / D / "plan_runs.py", t)
    for t in sorted((T / I).glob("p2_*_test.py")): run(t.stem, t)
    if name.endswith("tests/run.py"): run("E4/tests/run.py on the right evaluator", p, "--cmd", "%s {key} {observer} program-stdin {bytes}" % env["LOOM_EVALUATOR"])
    for t in ("a1_frames", "a4_compared", "a4_ends", "a1_deep", "a4_set", "a1_analysis") if not name.startswith(I) and "plan_runs" not in name else (): 
        if t != "a1_analysis" or patch == 2: run(t, W / "tools/checks/on_linux.py", T / D / (t + ".py"), env["LOOM_WORK"] + "/" + t)
shutil.rmtree(env["LOOM_WORK"]); shutil.rmtree(T)
print("%2d patch %d %s: %s\n   noticed by: %s\n   not by: %s" % (n, patch, what, "NOTICED" if seen else "NOT NOTICED", ", ".join(seen) or "nobody", ", ".join(quiet)), flush=True)
