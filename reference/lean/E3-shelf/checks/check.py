#!/usr/bin/env python3
"""The check of this folder: it builds without a warning, on Lean's three axioms, about the shelf's own programs.

    check.py              build here, audit, and Lean's kernel reads every theorem of this folder again
    check.py --fresh      the same from nothing in a temporary folder, ../E3 included
    check.py --faults     after a build: plants faults in copies; each must be noticed

One thread is used. Exit 1 if anything fails. ../E3 has its own checks; its check 3 makes the kernel read its theorems again."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
SHELF = [f"examples/{n}/program.json" for n in ("06-check-a-double", "08-prime-proof-tree", "09-shortest-walk", "10-pell-least-solution",
                                                     "11-planar-triangle", "13-code-distance", "07-exact-difference")]
SWAP = dict(zip(SHELF, (("main", "test"), ("rows", "s117"), ("ineq", "s000"), ("pair", "s7"), ("euler", "s006"), ("plainPair", "s24"), ("main", "test"))))   # one comparison in each


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                       env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, p.stdout


def check(place, say=print):
    files = sorted(place.glob("Shelf/**/*.lean"))
    text = "\n".join(re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S) for f in [place / "Shelf.lean", *files])
    for word in ("sorry", "axiom", "native_decide", "skipKernelTC", "implemented_by", "extern", "csimp", "unsafe"):
        if re.search(rf"\b{word}\b", text):
            say(f"the text has the word {word} outside a comment")
            return 1
    began = time.time()
    code, out = run(["lake", "build"], place)
    if code or "warning:" in out:
        say("\n".join(l for l in out.splitlines() if l.startswith(("error", "warning", "✖")))[-3000:])
        say("build: " + ("failed" if code else "warnings"))
        return 1
    say(f"build: passed in {time.time() - began:.0f} s")
    code, out = run(["lake", "env", "lean", "checks/Audit.lean"], place)
    say(re.sub(r"(?m)^\S+: info: ", "", out.strip())[-2000:])
    say(f"audit: {'failed' if code else 'passed'}")
    if code or not re.search(r"axioms: [1-9]\d* theorems", out) or any(f"program: {f.split('/')[1]} is that of the theorems" not in out for f in SHELF):
        return 1
    modules = [".".join(f.relative_to(place).with_suffix("").parts) for f in files]
    code, out = run(["lake", "env", "leanchecker", *modules], place)
    say(out.strip()[-2000:] + f"kernel again: {len(modules)} files {'failed' if code else 'passed'}")
    return 1 if code or not modules else 0


def copy(tmp, built):
    skip = shutil.ignore_patterns("__pycache__", *([] if built else [".lake"]))
    for d in (HERE, HERE.parent / "E3"):
        shutil.copytree(d, tmp / d.relative_to(ROOT), ignore=skip)
    for f in SHELF:
        (tmp / f).parent.mkdir(parents=True)
        shutil.copy(ROOT / f, tmp / f)
    return tmp / HERE.relative_to(ROOT)


FAULTS = [                                       # title, file, text, instead (and, if there is a fifth, everywhere, and that at the end);
                                                 # no old text: put at the end; for a program two operands are exchanged
    ("a proof is missing", "Shelf/Proved.lean", "  exact ShelfPell.smallest d a0 x y rs hr hy", "  sorry"),
    ("an axiom is added", "Shelf/Proved.lean", None, "\naxiom anything : False\n"),
    ("a false theorem goes in past the kernel", "Shelf/Walk/WalkMath.lean", "import Lean.Elab.Tactic.Omega\n",
     "import Lean.Elab.Tactic.Omega\nimport Lean.Elab.Command\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set (Lean.Name.mkSimple \"debug\" ++ Lean.Name.mkSimple (\"skipKernel\" ++ \"TC\")) true) <| "
     "Lean.addDecl (.thmDecl { name := `LoomE3.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
    ("the shelf's program 09 asks another question", SHELF[2], None, None),
    ("the shelf's program 10 asks another question", SHELF[3], None, None),
    ("a walk may use an edge against its direction", "Shelf/Walk/WalkMath.lean", "e ∈ G → Walk G e.v t es → Walk G e.u t (e :: es)", "e ∈ G → Walk G e.u t es → Walk G e.v t (e :: es)"),
    ("a definition's false example is called true", "Shelf/Proved.lean", "example : ¬ checkedRows 7 2 (Pell.start 2) (rows7 ++ rows7)", "example : checkedRows 7 2 (Pell.start 2) (rows7 ++ rows7)"),
    ("a price is off by one", "Shelf/Proved.lean", "0 .empty) ⟨5445, 433⟩", "0 .empty) ⟨5444, 433⟩"),
    ("the shelf's program 06 asks another question", SHELF[0], None, None),
    ("the shelf's program 08 asks another question", SHELF[1], None, None),
    ("the program of 06 in Lean calls every other pair a double", "Shelf/Double.lean", '(some (.lit (at_ "no") no))', '(some (.lit (at_ "no") yes))'),
    ("the program of 08 in Lean takes a row with q·t too large", "Shelf/Prime/Program.lean", """(.lit ⟨"rows","s124"⟩ (.case ⟨"truth",2⟩ 0""", """(.lit ⟨"rows","s124"⟩ (.case ⟨"truth",2⟩ 1"""),
    ("a right certificate needn't have the right product", "Shelf/Prime/Tree.lean", "| done {n g fs prev} : GoodRows n g fs fs.length prev (n - 1)", "| done {n g fs prev acc} : GoodRows n g fs fs.length prev acc"),
    ("1 is prime", "Shelf/Prime/Lucas.lean", "Prop := 2 ≤ n ∧ ∀ d", "Prop := 1 ≤ n ∧ ∀ d"),
    ("another program is shown to the check than to the theorems", "Shelf/Prime/Program.lean", "def power_demoDef : Def", "@[implemented_by checkDef] def power_demoDef : Def"),
    ("the theorem on 06 no longer says n = 2q", "Shelf/Double.lean", "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm",
     "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩"),
    ("the shelf's program 11 asks another question", SHELF[4], None, None),
    ("the shelf's program 13 asks another question", SHELF[5], None, None),
    ("the program of 11 in Lean asks for V - E + F = 0", "Shelf/Planar/Program.lean", """(.lit ⟨"eulerRoot","s034"⟩ (.nat 2))""", """(.lit ⟨"eulerRoot","s034"⟩ (.nat 0))"""),
    ("the program of 13 in Lean lets a row hold a 2", "Shelf/Code/Program.lean", """(.lit ⟨"vecScan","s9"⟩ (.nat 1))""", """(.lit ⟨"vecScan","s9"⟩ (.nat 2))"""),
    ("a face goes on at the dart itself, not at its opposite", "Shelf/Planar/Rotation.lean", "∃ r i, R[tail E (opposite d)]? = some r ∧ r[i]? = some (opposite d) ∧", "∃ r i, R[tail E d]? = some r ∧ r[i]? = some d ∧"),
    ("single points count as parts with edges", "Shelf/Planar/Rotation.lean", "∀ u, u < n → 0 < edges E u → points", "∀ u, u < n → points"),
    ("two choices of rows count as two words", "Shelf/Code/Distance.lean", "∀ S T, word n G S ≠ word n G T → d ≤", "∀ S T, S ≠ T → d ≤"),
    ("the theorem on 13 only says that no two words are nearer", "Shelf/Code/Distance.lean", "  (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧\n", ""),
    ("the theorem on 11 no longer has Euler's count, all proofs mended", "Shelf/Planar/Proved.lean", "rotationRun", "wholeRun", """
theorem LoomE3.ShelfPlanar.rotationRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n E R D F A, v = question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ Rotation n E R :=
  let ⟨n, E, R, D, F, A, e, hE, h⟩ := wholeRun σ v k o h hy; ⟨n, E, R, D, F, A, e, hE, h.1⟩
"""),
    ("the theorem on 13 no longer says that some two words are so near, all proofs mended", "Shelf/Code/Proved.lean", "distanceRun", "wholeRun", """
theorem LoomE3.ShelfCode.distanceRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧
      ∀ S T, word n G S ≠ word n G T → d ≤ distance (word n G S) (word n G T) :=
  let ⟨n, G, d, w, l, e, hG, h⟩ := wholeRun σ v k o h hy; ⟨n, G, d, w, l, e, hG, h.2⟩
"""),
    ("a definition for 11 is written otherwise, though it means the same", "Shelf/Planar/Rotation.lean", "Nat := if i + 1 = n then 0 else i + 1", "Nat := if n = i + 1 then 0 else i + 1"),
    ("a definition for 13 is written otherwise, though it means the same", "Shelf/Code/Distance.lean", "count (fun i => at_ x i ≠ at_ y i)", "count (fun i => at_ y i ≠ at_ x i)"),
    ("the shelf's program 07 asks another question", SHELF[6], None, None),
    ("the program of 07 in Lean gives 0 where b is larger", "Shelf/Difference.lean", "[⟨[.con0 order 1,.var,.var],equalBody⟩,", "[⟨[.con0 order 1,.var,.var],equalBody⟩,⟨[.con0 order 0,.var,.var],equalBody⟩,"),
    ("the price of 07 is one too high where no rule fits", "Shelf/Difference.lean", "  | _,_ => ⟨0,0⟩", "  | _,_ => ⟨1,0⟩"),
    ("the theorem on 07 no longer has the price, all proofs mended", "Shelf/Difference.lean", "everyRun", "wholeRun", """
theorem LoomE3.ShelfDifference.everyRun {x σ k o} (h : LoomE3.Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x) ∨ (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out :=
  (wholeRun h).imp_left fun h => ⟨h.1, h.2.1⟩
"""),
    ("another program, and a way of writing programs that hides it", "Shelf/Difference.lean", '(mt "same")', '(mt "sane")', "\ninstance : Repr LoomE3.Program := ⟨fun _ _ => \"a program\"⟩\n"),
    ("a value may come from a wrong branch", "Shelf/Meaning.lean", "| (i, e) :: rest => if i = j then", "| (i, e) :: rest => if i ≤ j then"),
    ("the theorem on 06 no longer speaks of a no", "Shelf/Double.lean", "(hv : o.result = .returned v) : v = answer x := by", "(hv : o.result = .returned v) (_ : v = yes := by assumption) : v = answer x := by"),
    ("a right certificate gets a yes only if it is let in", "Shelf/Prime/Proved.lean", "theorem accepts {n : Nat} {c : Value} (h : Good n c) :", "theorem accepts {n : Nat} {c : Value} (h : Good n c) (_ : c.ok program = true := by decide +kernel) :"),
    ("the edition lets a question in only if its certificate is let in", "Shelf/Prime/Proved.lean", "theorem enters_good {n c} (h : Good n c) :", "theorem enters_good {n c} (h : Good n c) (_ : c.ok program = true) :"),
    ("the theorem on 10 speaks of a0 > 0 only", "Shelf/Proved.lean", "(rs : List Pell501.Row) {σ : Schedule} {k : Pair} {o : Outcome}", "(rs : List Pell501.Row) {σ : Schedule} {k : Pair} {o : Outcome} (_ : 0 < a0 := by omega)"),
]


def faults():
    missed = 0
    for title, file, old, new, *more in FAULTS:
        with tempfile.TemporaryDirectory() as t:
            place = copy(Path(t), True)
            if file in SHELF:                    # exchange the two operands of one comparison
                f = Path(t) / file
                doc = json.loads(f.read_text(encoding="utf-8"))
                d, s = SWAP[file]
                doc["program"]["definitions"][d]["sites"][s][2].reverse()
                f.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            else:
                f = place / file
                body = f.read_text(encoding="utf-8")
                assert old is None or body.count(old) == 1 or more, title
                f.write_bytes((body + new if old is None else body.replace(old, new) + "".join(more)).encode("utf-8"))
            said = []
            code = check(place, lambda x: said.extend(str(x).splitlines()))
            missed += not code
            print(f"{'noticed' if code else 'NOT NOTICED'}: {title}: {(said or [''])[-1][:150]}", flush=True)
    print(f"{len(FAULTS) - missed} of {len(FAULTS)} faults noticed")
    return 1 if missed else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--faults" in sys.argv[1:]:
        return faults()
    if "--fresh" not in sys.argv[1:]:
        return check(HERE)
    with tempfile.TemporaryDirectory() as t:
        return check(copy(Path(t), False))


if __name__ == "__main__":
    sys.exit(main())
