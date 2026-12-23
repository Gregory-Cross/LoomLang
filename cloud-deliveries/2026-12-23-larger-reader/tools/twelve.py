#!/usr/bin/env python3
"""Twelve faults of the reader. twelve.py FOLDER [NUMBER...]: FOLDER is a built reference/lean/E3 (all patches applied) in a clone.
Each fault goes into a copy; then the folder's own checks run: build (with audit), compare, later, edition3. Prints which notice it.
Set LEAN_BIN to Lean's bin folder. Two copies at a time."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SRC = Path(sys.argv[1]).resolve(); ONLY = [int(a) for a in sys.argv[2:]]
R, P, N, M, D = "LoomE3/Names/Run.lean", "LoomE3/Price.lean", "LoomE3/Names/", "Main.lean", "LoomE3/Decode.lean"
F = [
 ("a refused division shows one digit too much as greatest construction, proof untouched", [(P, "lo := if b = 1 then a + 4 else 5, hi := a + 4 }", "lo := if b = 1 then a + 4 else 5, hi := a + 5 }")]),
 ("a refused division by one shows 5 as least construction", [(P, "lo := if b = 1 then a + 4 else 5, hi := a + 4 }", "lo := 5, hi := a + 4 }"),
   ("LoomE3/Width.lean", "      refine ⟨?_, by omega⟩\n      split\n      · next h1 =>", "      refine ⟨?_, by omega⟩\n      by_cases h1 : bits y = 1\n      ·")]),
 ("`mentions` forgets the names of quotient and remainder", [(N + "Memory.lean", "| .divided _ _ a b c => a = .formed m ∨ b = .formed m ∨ c = .formed m", "| .divided _ _ _ _ c => c = .formed m")]),
 ("the k-th value formed is value k only for runs without a division", [(N + "Paid.lean", "(key : Key) (a : Name)\n    (h : ((newRun", "(key : Key) (a : Name)\n    (_ : ∀ e ∈ (newRun D P σ x k).trace, formedBy e.base.row ≤ 1)\n    (h : ((newRun"),
   (N + "Paid.lean", "have hk := kth_value_formed D P σ x k i", "have hk := fun key a => kth_value_formed D P σ x k i key a h1")]),
 ("a number is paid for: the event is no longer said to have made it", [(N + "Paid.lean", "    (∃ e ∈ t, (.nat n, .formed m) ∈ e.act.made ∧ e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧\n      bits n ≤ paidC t ∧ bits n ≤ k.C := by",
   "    (∃ e ∈ t, (Key.nat n, Name.formed m) = (.nat n, .formed m) ∧ e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧\n      bits n ≤ paidC t ∧ bits n ≤ k.C := by"),
   (N + "Paid.lean", "  exact ⟨this.1, this.2, Nat.le_trans this.2 hk⟩", "  exact ⟨this.1.imp fun _ h => ⟨h.1, rfl, h.2.2⟩, this.2, Nat.le_trans this.2 hk⟩")]),
 ("the dividend of a division by zero gets the name of the document", [(R, "if y = 0 then .form (.tuple [D.zero, .nat a x])", "if y = 0 then .form (.tuple [D.zero, D.dress (.nat x)])")]),
 ("the remainder takes its number before the quotient", [(R, "    let a := R.form m (.nat q)\n    let b := R.form a.2 (.nat r)\n    let c := R.form b.2", "    let b := R.form m (.nat r)\n    let a := R.form b.2 (.nat q)\n    let c := R.form a.2")]),
 ("a refused short division may have been a funded one", [(P, "  | .getInside | .getOutside => [.getInside, .getOutside]\n", "  | .getInside | .getOutside => [.getInside, .getOutside]\n  | .divmodShort => [.divmodShort, .divmodFunded]\n")]),
 ("the standing zero is installed under a label", [(D, "found ++ [(.nat 0, .zero)]", 'found ++ [(.nat 0, .label "zero")]')]),
 ("a division by a computed zero is no division by zero: it takes the short row", [(P, "if y = 0 then .known .divmodZero (a + b + 3 + 1) 3", "if y = 0 ∧ x < 2 ^ 64 then .known .divmodZero (a + b + 3 + 1) 3")]),
 ("a division counts as sized also when short", [(M, "| [.mulNatural] | [.divmodFunded] => true", "| [.mulNatural] | [.divmodFunded] | [.divmodShort] => true")]),
 ("the division is right only for a divisor above zero", [("LoomE3/Width.lean", "(y = 0 → x / y = 0 ∧ x % y = x) := by", "(y = 0 → x / y = 0) := by"),
   ("LoomE3/Width.lean", "fun h => by subst h; simp⟩\n  subst e", "fun h => by subst h; simp⟩\n  subst e")]),
]
LEAN = os.environ["LEAN_BIN"]
def one(i):
    title, edits = F[i]
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        d = Path(t) / "reference/lean/E3"
        shutil.copytree(SRC, d)
        for f, a, b in edits:
            s = (d / f).read_text()
            if s.count(a) != 1: return f"{i+1:2} SETUP {title}: {s.count(a)} in {f}"
            (d / f).write_text(s.replace(a, b))
        env = {**os.environ, "PATH": LEAN + ":" + os.environ["PATH"], "LEAN_NUM_THREADS": "2"}
        run = lambda *a: (lambda p: (p.returncode, p.stdout + p.stderr))(subprocess.run(a, cwd=d, env=env, capture_output=True, text=True))
        out = []
        c, o = run("lake", "build", "LoomE3")
        err = next((l[:170] for l in o.split("\n") if "error:" in l), "")
        if c: out.append("build: " + err)
        else:
            c, o = run("lake", "env", "lean", "checks/Audit.lean")
            if c: out.append("audit")
        if run("lake", "build", "e3run")[0] == 0:
            for n in ("compare", "later", "edition3"):
                if (d / f"checks/{n}.py").exists():
                    c, o = run(sys.executable, "-B", f"checks/{n}.py")
                    if c: out.append(n + ": " + next((l.strip()[:120] for l in o.split("\n") if l.startswith("  ")), o.strip()[-120:]))
        return f"{i+1:2} {'NOTICED ' if out else 'MISSED  '}{title}" + "".join("\n      " + x for x in out)
with ThreadPoolExecutor(2) as p:
    for l in p.map(one, [i for i in range(len(F)) if not ONLY or i + 1 in ONLY]): print(l, flush=True)
