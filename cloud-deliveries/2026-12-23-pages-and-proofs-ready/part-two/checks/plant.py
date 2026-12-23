#!/usr/bin/env python3
"""plant.py TREE LOGFILE [--jobs N] [WORD...]   Plant faults in copies of a built tree and see which check notices.

TREE is a copy of the repository with PROOFS.patch applied and reference/lean/E3 built. For each fault the four checks of the
folder run, in the order quotes, pins, build, compare, and then leanchecker, each whether or not an earlier one failed (compare
and leanchecker only if e3run and the theorems still build). The control has no fault. Each row says which checks noticed."""
import os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

E3 = "reference/lean/E3/"
F, R, A, C = "LoomE3/Refused.lean", "LoomE3/Rules.lean", "LoomE3/Admission.lean", "LoomE3/Checks.lean"
P, T, PR = "LoomE3/Programs/Parity.lean", "LoomE3/Programs/TupleSum.lean", "LoomE3/Price.lean"
END = "    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧\n"
FAULTS = [                       # part, title, then file, text, instead ...
    ("definition", "a covered run: any finished end instead of e", F, END, END.replace("o.result = e", "o.result.finished = true")),
    ("definition", "a covered run: at most p paid, not p", F, END, END.replace("total o.trace = p", "total o.trace ≤ p")),
    ("definition", "a covered run: nothing said of what is left", F, END, END.replace("k = p + o.bal", "True")),
    ("definition", "said only of the allowance p itself", F, END, END.replace("p ≤ k →", "p = k →")),
    ("definition", "'exactly one outcome' is dropped", F, "∃ o, Runs P σ x k o ∧ (∀ o', Runs P σ x k o' → o' = o) ∧\n" + END, "∃ o, Runs P σ x k o ∧ True ∧\n" + END),
    ("definition", "a refusal may name either kind", F, "    (¬ p ≤ k → ∃ r, o.result = .cut r ∧\n      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C)))\n\n/-- It is enough to know the price, and",
     "    (¬ p ≤ k → ∃ r, o.result = .cut r ∧\n      (k.W < p.W ∨ k.C < p.C))\n\n/-- It is enough to know the price, and"),
    ("definition", "Returns: at some price", R, "abbrev Returns (P : Program) (x v : Value) (p : Pair) : Prop := Behaves P none x (.returned v) p",
     "abbrev Returns (P : Program) (x v : Value) (_p : Pair) : Prop := ∃ p, Behaves P none x (.returned v) p"),
    ("definition", "Solves: without the checks before entry", R, "∀ a, P.enters none (enc a) = true ∧ Returns", "∀ a, Returns"),
    ("definition", "Solves: no input need exist", R, "Nonempty A ∧ ∀ a, P.enters", "∀ a, P.enters"),
    ("definition", "Solves: on some input", R, "Nonempty A ∧ ∀ a, P.enters", "Nonempty A ∧ ∃ a, P.enters"),
    ("definition", "enters: the input isn't looked at", A, "P.admitted && x.ok P && P.screened", "P.admitted && P.screened"),
    ("definition", "enters: no screen", A, "P.admitted && x.ok P && P.screened", "P.admitted && x.ok P"),
    ("definition", "enters: every input passes, said so that proofs go through", A, "P.admitted && x.ok P && P.screened", "P.admitted && (x.ok P || true) && P.screened"),
    ("definition", "enters: every program passes the screen, said so that proofs go through", A, "P.admitted && x.ok P && P.screened", "P.admitted && x.ok P && (P.screened || true)"),
    ("definition", "the entry costs nothing", PR, ".known .topEntry 1 0", ".known .topEntry 0 0"),
    ("definition", "a sum costs 3p, not 4p", PR, "work := a + b + (m + 1) + 4 * pw a b", "work := a + b + (m + 1) + 3 * pw a b"),
    ("definition", "'leftover' dropped, and its proofs and behaves_iff changed with it", F, END, END.replace("k = p + o.bal", "True"),
     F, "total (outcome P σ x k).trace = p ∧ k = p + (outcome P σ x k).bal) ∧", "total (outcome P σ x k).trace = p ∧ True) ∧",
     F, "    have ha := account ho\n    rw [ht] at ha\n    exact ⟨hr, ht, Pair.ext' ha.1 ha.2⟩", "    exact ⟨hr, ht, trivial⟩"),
    ("program", "parity returns 0 for 1", P, '(1,.lit (at_ "oneBase") (.nat 1))]\n    (some', '(1,.lit (at_ "oneBase") (.nat 0))]\n    (some'),
    ("program", "the sum begins with the second field", T, '.lit ⟨"sum", "i0"⟩ (.nat 0)', '.lit ⟨"sum", "i0"⟩ (.nat 1)'),
    ("program", "two sites of the sum get one name (in its variants too)", T, '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)', "LoomE3/Programs/TupleSumWrong.lean", '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)'),
    ("program", "another name of the definition (in its variants too)", P, '⟨"parity",1,.plain body⟩', '⟨"remainder",1,.plain body⟩', "LoomE3/Programs/ParityWrong.lean", '⟨"parity", 1, .plain (', '⟨"remainder", 1, .plain ('),
    ("program", "gcd takes the smaller from itself", "LoomE3/Programs/Gcd.lean", '.prim (at_ "s0") .sub (.loc (at_ "b4") 2) (.loc (at_ "a5") 1)', '.prim (at_ "s0") .sub (.loc (at_ "b4") 1) (.loc (at_ "a5") 1)'),
    ("claim", "parity: the other remainder", P, "theorem solves : Solves program .nat (fun n => .nat (n % 2))", "theorem solves : Solves program .nat (fun n => .nat ((n + 1) % 2))"),
    ("claim", "parity: price without the entry", P, "Pair := entryQuote.price + price n", "Pair := price n"),
    ("claim", "parity: the coding sends every n to 0", P, "theorem solves : Solves program .nat (fun n => .nat (n % 2)) fullPrice :=\n  ⟨⟨0⟩, fun n => ⟨enters n, whole n⟩⟩",
     "theorem solves : Solves program (fun _ : Nat => .nat 0) (fun _ => .nat 0) (fun _ => fullPrice 0) :=\n  ⟨⟨0⟩, fun _ => ⟨enters 0, whole 0⟩⟩"),
    ("claim", "gcd: only pairs with an equal second number", "LoomE3/Programs/Gcd.lean",
     "theorem solves : Solves program (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2]) (fun q => .nat (Nat.gcd q.1 q.2))\n    (fun q => entryQuote.price + entryPrice q.1 q.2) :=\n  ⟨⟨(0, 0)⟩,",
     "theorem solves : Solves program (fun q : Nat => .tuple [.nat q, .nat q]) (fun q => .nat (Nat.gcd q q))\n    (fun q => entryQuote.price + entryPrice q q) :=\n  ⟨⟨0⟩,",
     "LoomE3/Programs/Gcd.lean", "    returns_of_price (correct q.1 q.2)⟩⟩\n", "    returns_of_price (correct q q)⟩⟩\n"),
    ("claim", "an impossible hypothesis is added", T, "theorem not_a_tuple {x : Value} (hx : ∀ vs, x ≠ .tuple vs) :", "theorem not_a_tuple {x : Value} (hx : ∀ vs, x ≠ .tuple vs) (_ : False) :"),
    ("claim", "the bound for the sum is 1 too large", T, "        (13 + 5 * bits l.length + 4 * bits (4 * bits l.length + 4)) ∧", "        (14 + 5 * bits l.length + 4 * bits (4 * bits l.length + 4)) ∧"),
    ("claim", "the bound for the sum is 1 too small", T, "        (13 + 5 * bits l.length + 4 * bits (4 * bits l.length + 4)) ∧", "        (12 + 5 * bits l.length + 4 * bits (4 * bits l.length + 4)) ∧"),
    ("claim", "THEOREMS.md gives 27 for 28", "THEOREMS.md", "its work is 28 plus", "its work is 27 plus"),
    ("claim", "a wrong version is replaced by the right program", "LoomE3/Programs/TupleSumWrong.lean", "def noStep : Program := variant 0 0", "def noStep : Program := variant 0 1"),
    ("definition", "visits are counted from 2", "LoomE3/Run.lean", "t.countP (fun e => decide (e.site = s)) + 1", "t.countP (fun e => decide (e.site = s)) + 2"),
    ("definition", "a refusal reports one unit of work too much", "LoomE3/Run.lean", ".work, q.work, q.lo, q.hi, b, q.operands⟩, b, t⟩", ".work, q.work + 1, q.lo, q.hi, b, q.operands⟩, b, t⟩"),
    ("trust", "a proof is left out", P, "theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by omega", "theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by admit"),
    ("trust", "a proof trusts the compiler", P, "simp only [List.map, fullPrice_sum]; decide +kernel", "simp only [List.map, fullPrice_sum]; decide +native"),
    ("trust", "a false theorem goes in without the kernel", "LoomE3/Programs/Lemmas.lean", "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Command\n",
     "LoomE3/Programs/Lemmas.lean", "namespace LoomE3\n", "namespace LoomE3\n\nset_option debug.skipKernelTC true in\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.addDecl (.thmDecl { name := `LoomE3.slipped, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
]


def main():
    args = sys.argv[1:]
    jobs = int(args.pop(args.index("--jobs") + 1)) if "--jobs" in args else 3
    args = [a for a in args if a != "--jobs"]
    tree, log, words = Path(args[0]).resolve(), Path(args[1]), args[2:]
    todo = [f for f in [("control", "nothing changed")] + FAULTS if not words or any(w in f[0] or w in f[1] for w in words)]
    for _, title, *edits in todo:
        for file, old in zip(edits[::3], edits[1::3]):
            n = (tree / E3 / file).read_text().count(old)
            assert n == 1, (title, file, n)

    def one(fault):
        part, title, *edits = fault
        began = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            place = Path(tmp) / "r"
            shutil.copytree(tree, place, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            here = place / E3
            for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
                f = here / file
                f.write_text(f.read_text().replace(old, new))
            def run(*a):
                p = subprocess.run(a, cwd=here, capture_output=True, text=True, env={**os.environ, "LEAN_NUM_THREADS": "1"})
                return p.returncode, p.stdout + p.stderr
            seen, first = [], ""
            def note(name, code, out):
                nonlocal first
                if code:
                    seen.append(name)
                    if not first:
                        lines = [l for l in out.split("\n") if re.search(r"error|warning|FAIL|NOT|uncaught|exception", l)] or out.strip().split("\n")
                        first = lines[0].strip()
                        m = re.search(r"(LoomE3/\S+\.lean):(\d+)", first)
                        if m:
                            names = [x for l in (here / m[1]).read_text().split("\n")[: int(m[2])] for x in re.findall(r"^(?:theorem|def|abbrev|example)\s*([\w.']*)", l)]
                            first += f"  [in {names[-1] or 'an example' if names else '?'}]"
            for name in ("quotes", "pins", "build"):
                note(name, *run(sys.executable, "-B", f"checks/{name}.py"))
            if run("lake", "build", "e3run")[0] == 0:
                note("compare", *run(sys.executable, "-B", "checks/compare.py"))
            if run("lake", "build", "LoomE3")[0] == 0:
                mods = [str(f.relative_to(here))[:-5].replace("/", ".") for f in sorted(here.glob("LoomE3/Programs/*.lean"))]
                note("leanchecker", *run("lake", "env", "leanchecker", *mods))
            return part, title, seen, first[:260].replace(tmp, ""), time.time() - began

    lines = []
    with ThreadPoolExecutor(jobs) as pool:
        for part, title, seen, first, s in pool.map(one, todo):
            lines.append(f"{part:10} | {title} | {', '.join(seen) or 'NOT NOTICED'} | {s:.0f} s\n             {first}")
            print(lines[-1], flush=True)
            log.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
