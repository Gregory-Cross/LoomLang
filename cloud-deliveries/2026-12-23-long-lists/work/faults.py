"""faults.py PATCHED-TREE SCRATCH SECOND.py PROGRAMS: plants ten faults, one at a time, in the patched evaluator.
Each must be noticed by compare.py; without a fault nothing may differ."""
import pathlib, shutil, subprocess, sys
import compare
tree, scratch, prog, n = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
FAULTS = [
 ("work short by one node", "common_work + 3 * (width + 1)", "common_work + 3 * width"),
 ("construction from bits(i), not bits(i+1)", "let d = Nat.bits (Nat.of_int (n+1)) in", "let d = Nat.bits (Nat.of_int n) in"),
 ("no put at the end", "Some n when n <= arity -> Some n", "Some n when n < arity -> Some n"),
 ("the member put counts one, whatever its width", "let _, placed_amount, placed_header = access_header 3 placed in", "let _, _, placed_header = access_header 3 placed in let placed_amount = 1 in"),
 ("outside takes a number", 'stage_action (Acquire (none,0,3)); nothing "out-of-range", none', 'ignore (fresh_name ()); stage_action (Acquire (none,0,3)); nothing "out-of-range", none'),
 ("exact construction refused", "if Nat.compare construction bc > 0 then begin", "if Nat.compare construction bc >= 0 then begin"),
 ("exact work refused", "if Nat.compare work bw > 0 then begin\n        fragment", "if Nat.compare work bw >= 0 then begin\n        fragment"),
 ("the old tuple is written into, though it may be held", "let reference = fresh_name () in\n          Values.add (staged_values ()) (* probe only *)~phase:\"Stage\" (* end probe only *)reference stored;\n          stage_action (Make (reference,edges,3))",
  "let reference = fresh_name () in\n          Values.add (staged_values ()) (* probe only *)~phase:\"Stage\" (* end probe only *)reference stored;\n          if n < arity then Values.add (staged_values ()) (* probe only *)~phase:\"Stage\" (* end probe only *)base stored;\n          stage_action (Make (reference,edges,3))"),
 ("the position isn't read for an empty tuple", "if Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0 then None, []\n        else begin\n          (* The width bound makes", "if arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0 then None, []\n        else begin\n          (* The width bound makes"),
 ("an analysis as the member put is refused", "            | _, Length x -> check x; None\n", "            | _, Length x -> check x; None\n            | _, Put (l,r,v) -> check l; check r; check v; None\n"),
]
want = sys.argv[5:] or [str(k) for k in range(len(FAULTS) + 1)]
missed = 0
for k in map(int, want):
    name, old, new = ("no fault", "", "") if k == 0 else FAULTS[k - 1]
    t = scratch / f"fault{k}"; shutil.rmtree(t, ignore_errors=True); shutil.copytree(tree, t)
    f = t / "reference/ocaml/src/program.ml"; s = f.read_bytes().decode()
    if k: assert s.count(old) == 1, (name, s.count(old)); f.write_bytes(s.replace(old, new).encode())
    subprocess.run([sys.executable, "build.py", str(t), str(t / "out")], check=True, stdout=subprocess.DEVNULL)
    count, diffs = compare.main(str(t / "out/evaluator"), prog, 0, n, quiet=True, workers=2)
    ok = bool(diffs) == bool(k); missed += not ok
    print(f"{k:2} {name}: {len(diffs)} of {sum(v for x, v in count.items() if x[:3] == 'end')} runs differ" + (f", first at {diffs[0][2][0]}" if diffs else "") + (f"; {sum(d[2][0] == '/broken' for d in diffs)} of them because the evaluator broke off" if any(d[2][0] == '/broken' for d in diffs) else "") + ("" if ok else "   MISSED"), flush=True)
    shutil.rmtree(t)
sys.exit(missed > 0)
