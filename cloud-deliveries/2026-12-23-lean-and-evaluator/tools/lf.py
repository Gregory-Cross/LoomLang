"""lf.py TREE WORK NAMES... : my faults in the Lean folder, each in a copy, each put to the checks named."""
import os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
tree, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); only = sys.argv[3:]
L = "reference/lean/E4/"
ALL = ["quotes","pins","build","compare","later","edition3","Statements","Beside","testset"]
F = {
 "1-shl-step": ([(L+"LoomE4/Price.lean","(b + 1 + R), cons := if x = 0","(b + R), cons := if x = 0")], ALL),
 "2-mul-digits": ([(L+"LoomE4/Digits.lean","some (columns (min (bits x) (bits (x * y))) (min (bits y) (bits (x * y))))","some (columns (bits x) (min (bits y) (bits (x * y))))")], ALL),
 "3-premise-never": ([(L+"LoomE4/Steps.lean","theorem short_steps_enough {x y : Nat} (h : bits x < bits y) :","theorem short_steps_enough {x y : Nat} (h : bits x < bits y) (_ : bits y < bits x) :")], ALL),
 "4-order-of-steps": ([(L+"LoomE4/Steps.lean","++ [.quotient, .head, .slot false, .slot true]\n\n","++ [.head, .quotient, .slot false, .slot true]\n\n")], ALL),
 "5-native": ([(L+"LoomE4/Width.lean","theorem bits_zero : bits 0 = 1 := by decide","theorem bits_zero : bits 0 = 1 := by decide +native")], ALL),
 "6-swap": ([("reference/lean/E3/LoomE3/New.lean",None,"import LoomE3.Value\ntheorem LoomE3.both : True := trivial\n"),("reference/lean/E3/LoomE3.lean","import LoomE3.Checks\n","import LoomE3.New\nimport LoomE3.Checks\n"),
     (L+"LoomE4/Refused.lean",'Refused.lean"','Refused.lean" reading "theorem refused_below_price" as "theorem refused_below_a_price"'),(L+"LoomE4/Steps.lean","namespace LoomE4\n","namespace LoomE4\ntheorem both : True := trivial\n")], ["edition3","Beside"]),
 "7-testset-blind": ([(L+"checks/testset.py","if ours[o] != theirs[o]:","if False:")], ["testset","faults testset"]),
 "8-audit-blind": ([(L+"checks/Audit.lean","if !bad.isEmpty then","if false && !bad.isEmpty then")], ["build","faults build"]),
}
def one(n):
    t = work/n; edits, checks = F[n]
    shutil.copytree(tree, t, ignore=shutil.ignore_patterns(".git"), symlinks=True)
    for f, a, b in edits:
        p = t/f; s = p.read_text(encoding="utf-8") if p.exists() else ""
        assert a is None or s.count(a) == 1, (n, f, s.count(a)); p.write_text(b if a is None else s.replace(a, b), encoding="utf-8")
    d = t/L; run = lambda *c: subprocess.run(c, cwd=d, capture_output=True, text=True, env=dict(os.environ, LEAN_NUM_THREADS="1")); out = []
    b = run("lake","build"); out.append("lake build %d" % b.returncode)
    if any(c in ("Beside",) for c in checks): run("lake","build","@loomE3/LoomE3")
    for c in checks:
        p = run("lake","env","lean","checks/%s.lean" % c) if c in ("Statements","Beside") else run(sys.executable,"-B","checks/faults.py",c.split()[1]) if c.startswith("faults") else run(sys.executable,"-B","checks/%s.py" % c)
        said = (p.stdout+p.stderr).strip().splitlines()
        out.append("%s %s%s" % (c, "SEEN" if p.returncode else "-", (" | " + next((l for l in said if "error" in l or l.startswith("  ")), said[-1] if said else "")[:170]) if p.returncode else "" if not c.startswith("faults") else " | "+said[-1]))
    shutil.rmtree(t); return n + "\n   " + "\n   ".join(out)
work.mkdir(exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, only or F): print(r, flush=True)
