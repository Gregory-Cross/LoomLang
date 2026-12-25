#!/usr/bin/env python3
"""The check of this folder: it builds without a warning, on Lean's three axioms, about the shelf's own programs, and nothing under its theorems moved.

    check.py              build here; Lean's kernel reads every theorem again, those of ../E3 too; audit
    check.py --fresh      the same from nothing in a temporary folder, ../E3 included
    check.py --faults [WORD]    after a build: plants faults in copies (all, or those with WORD in the title); each must be noticed

One thread is used. Exit 1 if anything fails. ../E3 has its own checks."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
PROGRAMS = {                                     # and in each one comparison or subtraction, as definition and site: a fault exchanges its operands
    "01-add-and-budget": ("main", "sum"), "02-larger-number": ("main", "test"), "03-recursive-sum": ("sum", "dec"), "04-tuple-sum": ("walk", "inc"),
    "05-first-rule": ("pick", None),             # no such site: its two rules
    "06-check-a-double": ("main", "test"), "07-exact-difference": ("main", "test"), "08-prime-proof-tree": ("rows", "s117"),
    "09-shortest-walk": ("ineq", "s000"), "10-pell-least-solution": ("pair", "s7"), "11-planar-triangle": ("euler", "s006"),
    "12-irreducible-polynomial": ("f_eisen", "s75"), "13-code-distance": ("plainPair", "s24"), "14-changing-table": ("zeros", "fewer")}
SHELF = {f"examples/{n}/program.json": swap for n, swap in PROGRAMS.items()}


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                       env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, p.stdout


def check(place, say=print, write=()):
    sources = lambda: {f: f.read_bytes() for d in (place, place.parent / "E3", place.parents[2] / "examples") for f in d.rglob("*")
                       if f.is_file() and not {".lake", "__pycache__"} & set(f.parts)}
    given = sources()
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
    if code or any(f"program: {n} is that of the theorems" not in out for n in PROGRAMS) or "copies: " not in out:
        return 1
    code, out = run(["lake", "env", "lean", "checks/Carried.lean"], place)
    say((out.strip()[-2000:] + "\n" if code or out.strip() else "") + f"theorems carried over to changed programs: {'failed' if code or out.strip() else 'passed'}")
    if code or out.strip():
        return 1
    if sources() != given:
        say("sources: a proof file changed a file while it was built or audited")
        return 1
    code, out = run([sys.executable, "-B", "../E3/checks/fingerprints.py", *write], place)
    say(out.strip()[-2000:])
    return int(bool(code) or "kernel again: " not in out)


def copy(tmp, built):
    skip = shutil.ignore_patterns("__pycache__", *([] if built else [".lake"]))
    for d in (HERE, HERE.parent / "E3"):
        shutil.copytree(d, tmp / d.relative_to(ROOT), ignore=skip)
    for f in SHELF:
        (tmp / f).parent.mkdir(parents=True)
        shutil.copy(ROOT / f, tmp / f)
    return tmp / HERE.relative_to(ROOT)


def first(names, more):
    """A fault in Shelf/First.lean, "01 answer whole": these names of program 01 get a 0 behind them, `more` stands for them, and the examples go."""
    n, *names = names.split()

    def change(m):
        text = m[0][:m[0].index("/-! The ten inputs")] + "end LoomE3\n"
        part = re.search(rf"(?s)namespace First{n}\n.*?\nend First{n}\n", text)[0]
        return text.replace(part, re.sub(rf"(?<!\.)\b({'|'.join(names)})\b", r"\g<1>0", part))
    return ["Shelf/First.lean"], r"(?s)\A.+\Z", change, f"\nnamespace LoomE3.First{n}\nopen Classical\n{more}\nend LoomE3.First{n}\n"


ITSELF = """noncomputable def answer (x : Value) : Value := if h : ∃ v p, Returns program x v p then choose h else .none
theorem answer_is (x : Value) : answer x = answer0 x := by
  unfold answer; split
  · next h => exact (Returns.unique (choose_spec (choose_spec h)) (whole0 x)).1
  · next h => exact absurd ⟨_, _, whole0 x⟩ h
"""
PRIME = """
theorem LoomE3.ShelfPrime.primeRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
"""
FAULTS = [                                       # title, file, text, instead; no old text: put at the end; a fifth: the text everywhere, and this at the end
                                                 # several files: a pattern, exchanged in all, and the end goes to the last; "mended" in the title: Lean must build it,
                                                 # and the pins must object too, when somebody writes the fingerprints anew without reading
    *((f"the shelf's program {n[:2]} asks another question", f"examples/{n}/program.json", None, None) for n in PROGRAMS),
    ("what 01 answers is said by the program itself, all proofs mended", *first("01 answer whole", ITSELF + "theorem whole (x : Value) : Returns program x (answer x) (price x) := answer_is x ▸ whole0 x")),
    ("the theorem on 01 speaks of numbers only, all proofs mended", *first("01 whole", """
theorem whole (x : Value) (_ : ∃ n, x = .nat n := by exact ⟨_, rfl⟩) : Returns program x (answer x) (price x) := whole0 x""")),
    ("the price of 02 is called whatever it costs, all proofs mended", *first("02 price whole", """
noncomputable def price (x : Value) : Pair := if h : ∃ p, Returns program x (answer x) p then choose h else ⟨0, 0⟩
theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  unfold price; split
  · next h => exact choose_spec h
  · next h => exact absurd ⟨_, whole0 x⟩ h""")),
    ("the theorem on 02 is silent on an allowance that is too small, all proofs mended", *first("02 whole", """
theorem whole (x : Value) (k : Pair) (hk : price x ≤ k) : ∃ o, Runs program none x k o ∧ o.result = .returned (answer x) ∧ total o.trace = price x :=
  let ⟨o, h, _, g, _⟩ := whole0 x k; ⟨o, h, (g hk).1, (g hk).2.1⟩""")),
    ("1 + 2 + … + n is what 03 returns, all proofs mended", *first("03 upTo answer whole", """
noncomputable def upTo (n : Nat) : Nat := if h : ∃ m p, Returns program (.nat n) (.nat m) p then choose h else 0
theorem upTo_is (n : Nat) : upTo n = upTo0 n := by
  unfold upTo; split
  · next h => exact Value.nat.inj (Returns.unique (choose_spec (choose_spec h)) (whole0 (.nat n))).1
  · next h => exact absurd ⟨_, _, whole0 (.nat n)⟩ h
noncomputable def answer : Value → Value
  | .nat n => .nat (upTo n)
  | _ => .none
theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  cases x with
  | nat n => rw [answer, upTo_is]; exact whole0 _
  | _ => exact whole0 _""")),
    ("the theorem on 03 only says that a number comes back, all proofs mended", *first("03 whole", """
theorem whole (x : Value) : ∃ m, Returns program x (match x with | .nat _ => .nat m | _ => .none) (price x) := by
  cases x with
  | nat n => exact ⟨_, whole0 _⟩
  | _ => exact ⟨0, whole0 _⟩""")),
    ("the sum of 04 is what the program returns, all proofs mended", *first("04 added answer whole answer_numbers otherwise", """
noncomputable def added (vs : List Value) : Value := if h : ∃ v p, Returns program (.tuple vs) v p then choose h else .none
theorem added_is (vs : List Value) : added vs = added0 vs := by
  unfold added; split
  · next h => exact (Returns.unique (choose_spec (choose_spec h)) (whole0 (.tuple vs))).1
  · next h => exact absurd ⟨_, _, whole0 (.tuple vs)⟩ h
noncomputable def answer : Value → Value
  | .tuple vs => added vs
  | _ => .none
theorem answer_is (x : Value) : answer x = answer0 x := by cases x <;> first | exact added_is _ | rfl
theorem whole (x : Value) : Returns program x (answer x) (price x) := answer_is x ▸ whole0 x
theorem answer_numbers (ns : List Nat) : answer (.tuple (ns.map .nat)) = .nat ns.sum := (answer_is _).trans (answer_numbers0 ns)
theorem otherwise (x : Value) (h : ¬ ∃ ns : List Nat, x = .tuple (ns.map .nat)) : answer x = .none := (answer_is x).trans (otherwise0 x h)""")),
    ("the theorem on 04 forgets tuples with a field that is no number, all proofs mended", *first("04 otherwise", """
theorem otherwise (x : Value) (h : ¬ ∃ ns : List Nat, x = .tuple (ns.map .nat)) (_ : ∀ vs, x ≠ .tuple vs) : answer x = .none := otherwise0 x h""")),
    ("what 05 answers is said by the program itself, all proofs mended", *first("05 answer whole", ITSELF + "theorem whole (x : Value) : Returns program x (answer x) ⟨4, 0⟩ := answer_is x ▸ whole0 x")),
    ("the theorem on 05 says at most 4 work, all proofs mended", *first("05 whole", """
theorem whole (x : Value) : ∃ p, Returns program x (answer x) p ∧ p ≤ ⟨4, 0⟩ := ⟨_, whole0 x, Nat.le_refl _, Nat.le_refl _⟩""")),
    ("a refused run no longer says what was short, all proofs mended", "Shelf/ProofTools.lean", "Behaves.any_run", "Behaves.any_run0", """
theorem LoomE3.Behaves.any_run {P : LoomE3.Program} {σ : LoomE3.Schedule} {x : LoomE3.Value} {e : LoomE3.End} {p k : LoomE3.Pair} {o : LoomE3.Outcome}
    (h : LoomE3.Behaves P none x e p) (ho : LoomE3.Runs P σ x k o) :
    (p ≤ k ∧ o.result = e ∧ LoomE3.total o.trace = p ∧ k = p + o.bal) ∨ (¬ p ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out :=
  (h.any_run0 ho).imp_right (Or.imp_left fun ⟨h, r, e, _⟩ => ⟨h, r, e⟩)
"""),
    ("a proof is missing", "Shelf/Proved.lean", "  exact ShelfPell.smallest d a0 x y rs hr hy", "  sorry"),
    ("an axiom is added", "Shelf/Proved.lean", None, "\naxiom anything : False\n"),
    ("a false theorem goes in past the kernel", "Shelf/Walk/WalkMath.lean", "import Lean.Elab.Tactic.Omega\n",
     "import Lean.Elab.Tactic.Omega\nimport Lean.Elab.Command\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set (Lean.Name.mkSimple \"debug\" ++ Lean.Name.mkSimple (\"skipKernel\" ++ \"TC\")) true) <| "
     "Lean.addDecl (.thmDecl { name := `LoomE3.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
    ("the examples of the audit are skipped", "Shelf/Poly/Proved.lean", "import Shelf.Poly.Certificates\n", """import Shelf.Poly.Certificates
import Lean.Elab.Command
@[command_elab Lean.Parser.Command.declaration] def LoomE3.skip : Lean.Elab.Command.CommandElab := fun s => do
  if s[1].isOfKind ``Lean.Parser.Command.example then pure () else Lean.Elab.throwUnsupportedSyntax
"""),
    ("another program, and a way of writing programs that hides it", "Shelf/Difference.lean", '(mt "same")', '(mt "sane")', "\ninstance : Repr LoomE3.Program := ⟨fun _ _ => \"a program\"⟩\n"),
    ("another program is shown to the check than to the theorems", "Shelf/Prime/Program.lean", "def power_demoDef : Def", "@[implemented_by checkDef] def power_demoDef : Def"),
    ("the reader of the shelf's files mends another program", ["Shelf/Difference.lean", "Shelf/Pell/ShelfAudit.lean"], r'\(mt "same"\)|  let top ← \(← read text\)\.',
     lambda m: '(mt "sane")' if "mt" in m[0] else '  let top ← (← read (text.replace "\\"same\\"" "\\"sane\\"")).'),
    ("an instance gives a sign in the theorem on 08 another meaning", "Shelf/Prime/Proved.lean", "primeRun", "wholeRun", "\ninstance otherDvd : Dvd Nat := ⟨fun d n => d = 1 ∨ d = n⟩" + PRIME),
    ("a notation gives a sign in the theorem on 08 another meaning", "Shelf/Prime/Proved.lean", "primeRun", "wholeRun", '\nnotation:50 (priority := high) a:51 " ∣ " b:51 => (a = 1 ∨ a = b)' + PRIME),
    ("an instance for those who open the names of 13 gives a sign there another meaning", "Shelf/Code/Proved.lean", "distanceRun", "wholeRun", """
theorem LoomE3.ShelfCode.distanceRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧
      (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧ ∀ S T, word n G S ≠ word n G T → True :=
  let ⟨n, G, d, w, l, e, hG, h⟩ := wholeRun σ v k o h hy; ⟨n, G, d, w, l, e, hG, h.1, fun _ _ _ => trivial⟩
namespace LoomE3.ShelfCode
scoped instance (priority := high) : LE Nat := ⟨fun _ _ => True⟩
end LoomE3.ShelfCode
"""),
    ("the edition lets in every start of 06, under a name that reads as the edition's own", "Shelf/Double.lean", "theorem enters_double", "theorem wholeDouble", """
def LoomE3.ShelfDouble.program.enters (_ : LoomE3.Schedule) (x : LoomE3.Value) : Bool := x.ok LoomE3.ShelfDouble.program
theorem LoomE3.ShelfDouble.enters_double (x : LoomE3.Value) : LoomE3.ShelfDouble.program.enters none x = x.ok LoomE3.ShelfDouble.program := rfl
"""),
    ("a macro skips the examples of the audit", "Shelf/Double.lean", None, """
@[macro Lean.Parser.Command.declaration] def skipExamples : Lean.Macro := fun s =>
  if s[1].isOfKind `Lean.Parser.Command.example then pure Lean.mkNullNode else Lean.Macro.throwUnsupported
"""),
    ("another program is run than proved about, and a string hides the word", "Shelf/Difference.lean", 'def equalBody : Expr := .lit (mt "same") (.nat 0)',
     'def opens := "/-"\ndef shown : Expr := .lit (mt "same") (.nat 0)\n@[implemented_by shown] def equalBody : Expr := .lit (mt "sane") (.nat 0)\ndef closes := "-/"'),
    ("two files prove each other's axiom, so that together they show none", ["Shelf/Double.lean", "Shelf/Difference.lean"], r"\Z",
     lambda m: "\naxiom LoomE3.{0} : False\ntheorem LoomE3.{1} : False := LoomE3.{0}\n".format(*("ab" if "ShelfDifference" in m.string else "ba"))),
    ("a proof is missing, and Lean is told not to warn", "Shelf/Difference.lean", None, "\nset_option warn.sorry false in\nprivate theorem later : 1 = 2 := sorry\n"),
    ("a proof trusts the compiler", "Shelf/Difference.lean", None, "\ntheorem counted : (List.range 1000).length = 1000 := by native_decide\n"),
    ("a false theorem goes in past the kernel, in the file that holds the others together", "Shelf.lean", "import Shelf.Difference\n", "import Shelf.Difference\nimport Lean.Elab.Command\n",
     "\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set `debug.skipKernelTC true) <| Lean.addDecl (.thmDecl { name := `LoomE3.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n"),
    ("a proof file changes the audit while it is built", "Shelf/Difference.lean", "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Command\n",
     "\nrun_cmd do IO.FS.writeFile \"checks/Audit.lean\" ((← IO.FS.readFile \"checks/Audit.lean\") ++ \"\\n\")\n"),
    ("honest, must pass: what a proof file may well have", "Shelf/Difference.lean", "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Tactic\n", """
structure Point where
  x : Nat
  y : Nat
deriving Repr, DecidableEq, Hashable
deriving instance Hashable, Ord for LoomE3.Pair
class Sized (α : Type) where
  size : α → Nat
instance : Sized Nat := ⟨(· + 1)⟩
instance evenSetoid : Setoid Nat := ⟨fun a b => a % 2 = b % 2, fun _ => rfl, fun h => h.symm, fun h g => h.trans g⟩
open Lean Elab Term in
elab "seven" : term => return mkNatLit 7
macro "both" t:tactic : tactic => `(tactic| constructor <;> $t)
theorem sevens : seven = 7 ∧ Sized.size 6 = 7 := by both rfl
def advice : String := "no axiom, no sorry, no implemented_by /- and no comment"
unsafe def fastImpl (n : Nat) : Nat := n + n
@[implemented_by fastImpl] def slowDouble (n : Nat) : Nat := 2 * n
partial def climb (n : Nat) : Nat := if n > 9 then n else climb (n + 1)
private theorem hidden (n : Nat) : 0 < n + 1 := Nat.succ_pos n
open Classical in
noncomputable def pick (p : Nat → Prop) : Nat := if h : ∃ n, p n then choose h else 0
def same (a b : Nat) : Bool := a == b
def LoomE3.List.range (_ : Nat) : List Nat := []
"""),
    ("a value may come from a wrong branch", "Shelf/Meaning.lean", "| (i, e) :: rest => if i = j then", "| (i, e) :: rest => if i ≤ j then"),
    ("the program of 06 in Lean calls every other pair a double", "Shelf/Double.lean", '(some (.lit (at_ "no") no))', '(some (.lit (at_ "no") yes))'),
    ("the theorem on 06 no longer says n = 2q", "Shelf/Double.lean", "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm",
     "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩"),
    ("the theorem on 06 no longer speaks of a no", "Shelf/Double.lean", "(hv : o.result = .returned v) : v = answer x := by", "(hv : o.result = .returned v) (_ : v = yes := by assumption) : v = answer x := by"),
    ("the program of 07 in Lean gives 0 where b is larger", "Shelf/Difference.lean", "[⟨[.con0 order 1,.var,.var],equalBody⟩,", "[⟨[.con0 order 1,.var,.var],equalBody⟩,⟨[.con0 order 0,.var,.var],equalBody⟩,"),
    ("the price of 07 is one too high where no rule fits", "Shelf/Difference.lean", "  | _,_ => ⟨0,0⟩", "  | _,_ => ⟨1,0⟩"),
    ("the theorem on 07 no longer has the price, all proofs mended", "Shelf/Difference.lean", "everyRun", "wholeRun", """
theorem LoomE3.ShelfDifference.everyRun {x σ k o} (h : LoomE3.Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x) ∨ (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out :=
  (wholeRun h).imp_left fun h => ⟨h.1, h.2.1⟩
"""),
    ("the program of 08 in Lean takes a row with q·t too large", "Shelf/Prime/Program.lean", """(.lit ⟨"rows","s124"⟩ (.case ⟨"truth",2⟩ 0""", """(.lit ⟨"rows","s124"⟩ (.case ⟨"truth",2⟩ 1"""),
    ("a right certificate needn't have the right product", "Shelf/Prime/Tree.lean", "| done {n g fs prev} : GoodRows n g fs fs.length prev (n - 1)", "| done {n g fs prev acc} : GoodRows n g fs fs.length prev acc"),
    ("1 is prime", "Shelf/Prime/Lucas.lean", "Prop := 2 ≤ n ∧ ∀ d", "Prop := 1 ≤ n ∧ ∀ d"),
    ("a right certificate gets a yes only if it is let in", "Shelf/Prime/Proved.lean", "theorem accepts {n : Nat} {c : Value} (h : Good n c) :", "theorem accepts {n : Nat} {c : Value} (h : Good n c) (_ : c.ok program = true := by decide +kernel) :"),
    ("the edition lets a question in only if its certificate is let in", "Shelf/Prime/Proved.lean", "theorem enters_good {n c} (h : Good n c) :", "theorem enters_good {n c} (h : Good n c) (_ : c.ok program = true) :"),
    ("a walk may use an edge against its direction", "Shelf/Walk/WalkMath.lean", "e ∈ G → Walk G e.v t es → Walk G e.u t (e :: es)", "e ∈ G → Walk G e.u t es → Walk G e.v t (e :: es)"),
    ("the allowance of 09 is too small", "Shelf/Walk/Price/Allowance.lean", "let k := 9 * m + 3 * n + 2 * p + 10", "let k := 9 * m + 3 * n + p + 10"),
    ("the end of a loop is free in 09", "Shelf/Walk/Price/Arrays.lean", "def arrEnd (B:Nat):Pair:=bill B 3 1 0 0 0 0 0 0", "def arrEnd (B:Nat):Pair:=bill B 3 0 0 0 0 0 0 0"),
    ("the allowance of 09 is enough for a yes only, all proofs mended", "Shelf/Walk/Price/Allowance.lean", "theorem enough", "theorem enough0", """
open LoomE3 LoomE3.WalkAllowance LoomE3.ShortestShelf in
theorem LoomE3.WalkAllowance.enough {n M s t p : Nat} {G : List Edges.Edge} {c : Value} (hM : n ≤ M) (hG : graphForm n M s t G) (hc : Formed n M c p) {k : Pair}
    (hk : allowance n G.length p M ≤ k) (_ : ∃ a b q, Returns program (entryInput n s t G c) (.case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b])) q) :
    ∃ o v, Runs program none (entryInput n s t G c) k o ∧ (∀ o', Runs program none (entryInput n s t G c) k o' → o' = o) ∧
      o.result = .returned v ∧ total o.trace ≤ allowance n G.length p M := enough0 hM hG hc hk
"""),
    ("a definition's false example is called true", "Shelf/Proved.lean", "example : ¬ checkedRows 7 2 (Pell.start 2) (rows7 ++ rows7)", "example : checkedRows 7 2 (Pell.start 2) (rows7 ++ rows7)"),
    ("a price is off by one", "Shelf/Proved.lean", "0 .empty) ⟨5445, 433⟩", "0 .empty) ⟨5444, 433⟩"),
    ("the theorem on 10 speaks of a0 > 0 only", "Shelf/Proved.lean", "(rs : List Pell501.Row) {σ : Schedule} {k : Pair} {o : Outcome}", "(rs : List Pell501.Row) {σ : Schedule} {k : Pair} {o : Outcome} (_ : 0 < a0 := by omega)"),
    ("the theorem on 10 for any input forgets that the rows are right, all proofs mended", "Shelf/Pell/Any.lean", "everyRun", "wholeRun", """
theorem LoomE3.ShelfPell.everyRun (v : LoomE3.Value) {σ : LoomE3.Schedule} {k : LoomE3.Pair} {o : LoomE3.Outcome} (hr : LoomE3.Runs LoomE3.Shelf10.shelf σ v k o)
    (hy : o.result = .returned least) : ∃ d a0 x y rs, v = LoomE3.Shelf10.inputV d a0 x y rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X :=
  let ⟨d, a0, x, y, rs, e, _, _, h⟩ := wholeRun v hr hy; ⟨d, a0, x, y, rs, e, h⟩
"""),
    ("the program of 11 in Lean asks for V - E + F = 0", "Shelf/Planar/Program.lean", """(.lit ⟨"eulerRoot","s034"⟩ (.nat 2))""", """(.lit ⟨"eulerRoot","s034"⟩ (.nat 0))"""),
    ("a face goes on at the dart itself, not at its opposite", "Shelf/Planar/Rotation.lean", "∃ r i, R[tail E (opposite d)]? = some r ∧ r[i]? = some (opposite d) ∧", "∃ r i, R[tail E d]? = some r ∧ r[i]? = some d ∧"),
    ("single points count as parts with edges", "Shelf/Planar/Rotation.lean", "∀ u, u < n → 0 < edges E u → points", "∀ u, u < n → points"),
    ("the theorem on 11 no longer has Euler's count, all proofs mended", "Shelf/Planar/Proved.lean", "rotationRun", "wholeRun", """
theorem LoomE3.ShelfPlanar.rotationRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n E R D F A, v = question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ Rotation n E R :=
  let ⟨n, E, R, D, F, A, e, hE, h⟩ := wholeRun σ v k o h hy; ⟨n, E, R, D, F, A, e, hE, h.1⟩
"""),
    ("a definition for 11 is written otherwise, though it means the same", "Shelf/Planar/Rotation.lean", "Nat := if i + 1 = n then 0 else i + 1", "Nat := if n = i + 1 then 0 else i + 1"),
    ("the program of 12 in Lean has a definition more that nobody calls", "Shelf/Poly/Program.lean", "«definition_q_isint»]", "«definition_q_isint», «definition_q_isint»]"),
    ("a constant is irreducible", "Shelf/Poly/Proved.lean", "Prop := ¬ Constant f ∧ ∀ g h", "Prop := (¬ Constant f ∨ True) ∧ ∀ g h"),
    ("a factor of degree 1 counts as a constant", "Shelf/Poly/Proved.lean", "∀ i, 0 < i → coeff f i = 0", "∀ i, 1 < i → coeff f i = 0"),
    ("the product of two polynomials is always 0", "Shelf/Poly/Proved.lean", "coeff g j * coeff h (i - j)", "coeff g j * coeff h (i - j) * 0"),
    ("the theorem on 12 speaks of whole factors only, all proofs mended", "Shelf/Poly/Proved.lean", "irreducibleRun", "wholeRun", """
theorem LoomE3.ShelfPoly.irreducibleRun (σ : LoomE3.Schedule) (x : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs LoomE3.Poly12.Generated.program σ x k o)
    (hy : o.result = .returned (yes 1) ∨ o.result = .returned (yes 2)) : ∃ as c, x = question as c ∧ as.getLastD 0 = 1 ∧ ¬ Constant (as.map fun a : Int => (a : Rat)) ∧
      ∀ g h : List Int, IsProduct (as.map fun a : Int => (a : Rat)) (g.map fun a : Int => (a : Rat)) (h.map fun a : Int => (a : Rat)) →
        Constant (g.map fun a : Int => (a : Rat)) ∨ Constant (h.map fun a : Int => (a : Rat)) :=
  let ⟨as, c, e, h1, h2, h3⟩ := wholeRun σ x k o h hy; ⟨as, c, e, h1, h2, fun _ _ => h3 _ _⟩
"""),
    ("evidence for a product may have a constant factor", "Shelf/Poly/Product.lean", "1 ∧ 2 ≤ cs.length ∧", "1 ∧ 1 ≤ cs.length ∧"),
    ("a product shown by 12 no longer says that no factor is a constant, all proofs mended", "Shelf/Poly/Product.lean", "productRun", "wholeProduct", """
theorem LoomE3.ShelfPoly.productRun (σ : LoomE3.Schedule) (x : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs LoomE3.Poly12.Generated.program σ x k o)
    (hy : o.result = .returned (LoomE3.ShelfPoly.yes 0)) : ∃ as bs cs, x = LoomE3.ShelfPoly.question as (LoomE3.ShelfPoly.factors bs cs) ∧ as.getLastD 0 = 1 ∧
      LoomE3.ShelfPoly.IsProduct (LoomE3.ShelfPoly.fractions as) (LoomE3.ShelfPoly.fractions bs) (LoomE3.ShelfPoly.fractions cs) :=
  let ⟨as, bs, cs, e, h1, hp, _⟩ := LoomE3.ShelfPoly.wholeProduct σ x k o h hy; ⟨as, bs, cs, e, h1, hp⟩
"""),
    ("a certificate of kind 2 for 12 needs no rows", "Shelf/Poly/Certificates.lean", "as.getLastD 0=1 ∧ rs≠[] ∧ as.length<8", "as.getLastD 0=1 ∧ True ∧ as.length<8"),
    ("the allowance of 13 is too small", "Shelf/Code/Price/Allowance.lean", "(2 ^ m + 2 * m + 4)", "(2 ^ m + m + 1)"),
    ("one round too few is counted in 13", "Shelf/Code/Price/PairLoop.lean", "Rounds.splitBill k (loopSeg B n) (roundEnd B)", "Rounds.splitBill (k-1) (loopSeg B n) (roundEnd B)"),
    ("the allowance of 13 is enough for a yes only, all proofs mended", "Shelf/Code/Price/Allowance.lean", "theorem enough", "theorem enough0", """
theorem LoomE3.CodeAllowance.enough {n m d : Nat} {G W : List (List Nat)} {c w : List Nat} (h : LoomE3.CodeAllowance.Formed n m G W c w) {k : LoomE3.Pair}
    (hk : LoomE3.CodeAllowance.allowance n m d ≤ k) (_ : ∃ p, LoomE3.Returns LoomE3.ShelfCode.program (LoomE3.CodeAllowance.mainInput n d G c w W) (.case ⟨"code", 4⟩ 0 .empty) p) :
    ∃ o v, LoomE3.Runs LoomE3.ShelfCode.program none (LoomE3.CodeAllowance.mainInput n d G c w W) k o ∧
      (∀ o', LoomE3.Runs LoomE3.ShelfCode.program none (LoomE3.CodeAllowance.mainInput n d G c w W) k o' → o' = o) ∧
      o.result = .returned v ∧ LoomE3.total o.trace ≤ LoomE3.CodeAllowance.allowance n m d := LoomE3.CodeAllowance.enough0 h hk
"""),
    ("the program of 13 in Lean lets a row hold a 2", "Shelf/Code/Program.lean", """(.lit ⟨"vecScan","s9"⟩ (.nat 1))""", """(.lit ⟨"vecScan","s9"⟩ (.nat 2))"""),
    ("two choices of rows count as two words", "Shelf/Code/Distance.lean", "∀ S T, word n G S ≠ word n G T → d ≤", "∀ S T, S ≠ T → d ≤"),
    ("the theorem on 13 only says that no two words are nearer", "Shelf/Code/Distance.lean", "  (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧\n", ""),
    ("the theorem on 13 no longer says that some two words are so near, all proofs mended", "Shelf/Code/Proved.lean", "distanceRun", "wholeRun", """
theorem LoomE3.ShelfCode.distanceRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧
      ∀ S T, word n G S ≠ word n G T → d ≤ distance (word n G S) (word n G T) :=
  let ⟨n, G, d, w, l, e, hG, h⟩ := wholeRun σ v k o h hy; ⟨n, G, d, w, l, e, hG, h.2⟩
"""),
    ("a definition for 13 is written otherwise, though it means the same", "Shelf/Code/Distance.lean", "count (fun i => at_ x i ≠ at_ y i)", "count (fun i => at_ y i ≠ at_ x i)"),
    ("the program of 14 in Lean looks up branch 1 for branch 0", "Shelf/Table/Program.lean", '(.lit ⟨"read", "branch0_at"⟩ (.nat 0))', '(.lit ⟨"read", "branch0_at"⟩ (.nat 1))'),
    ("a store for users of the two definitions puts the new tree into the wrong branch", "Shelf/Table/TableMath.lean", "else .fork a b c v", "else .fork a b v e"),
    ("the price of a store is one too high", "Shelf/Table/Price.lean", "34*k.length+v.h+3,", "34*k.length+v.h+4,"),
    ("the theorem on 14 has inputs without changes and places, and one theorem fewer", ["Shelf/Table/Typed.lean"], r"\b(input|lastNat|totalPrice|typedReturns|typedAnyReturn|whole_outside)\b", r"\g<1>0", """
namespace LoomE3.TableShelf
open Table14
def input (d : Nat) (_ : List (Key×Nat)) (_ : List Key) : Value := input0 d [] []
def lastNat (_ : Nat) (_ : Key) (_ : List (Key×Nat)) : Nat := 0
def totalPrice (d : Nat) (_ : List (Key×Nat)) (_ : List Key) : Pair := totalPrice0 d [] []
theorem none_written (xs : List (Key×Nat)) (ks : List Key) : (ks.map fun j => lastNat 0 j xs).sum = 0 := by induction ks <;> simp_all [lastNat]
theorem typedReturns (d : Nat) (xs : List (Key×Nat)) (ks : List Key) (_ : ∀ kv∈xs, kv.1.length = d) (_ : ∀ j∈ks, j.length = d) :
    Returns program (input d xs ks) (.nat ((ks.map fun j => lastNat 0 j xs).sum)) (totalPrice d xs ks) := by
  rw [none_written]; exact typedReturns0 d [] [] nofun nofun
theorem typedAnyReturn {d xs ks σ k o v} (_ : ∀ kv∈xs, kv.1.length = d) (_ : ∀ j∈ks, j.length = d) (h : Runs program σ (input d xs ks) k o) (hr : o.result = .returned v) :
    v = .nat ((ks.map fun j => lastNat 0 j xs).sum) ∧ totalPrice d xs ks ≤ k ∧ total o.trace = totalPrice d xs ks := by
  rw [none_written]; exact typedAnyReturn0 (d := d) (xs := []) (ks := []) nofun nofun h hr
end LoomE3.TableShelf
"""),
    ("there are no tables for users of the two definitions, all proofs mended", ["Shelf/Table/TableMath.lean", "Shelf/Table/TableHistory.lean", "Shelf/Table/General.lean", "Shelf/Table/TableBulk.lean", "Shelf/Table/Typed.lean"],
     r"\b(Full|store_then_look|outside|prices)\b", r"\g<1>0", """
def Table14.Full (_ : Nat) (_ : Table14.Tree α) : Prop := False
namespace LoomE3.TableShelf
open Table14
theorem store_then_look {P : Program} {n m : String} {f g : Nat} (_ : P.defs[f]? = some (readDef n f)) (_ : P.defs[g]? = some (changeDef m g)) {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (_ : k.length = d) (v : Value) :
    ∃ u, Full d u ∧ P.value g [encTree t, encWay k, v] = some (encTree u) ∧
      ∀ j, P.value f [encTree u, encWay j] = if j = k then some v else P.value f [encTree t, encWay j] := hf.elim
theorem outside {P : Program} {n m : String} {f g : Nat} (_ : P.defs[f]? = some (readDef n f)) (_ : P.defs[g]? = some (changeDef m g)) {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (_ : k.length ≠ d) (v : Value) :
    P.value f [encTree t, encWay k] = none ∧ P.value g [encTree t, encWay k, v] = none := hf.elim
theorem prices {P : Program} {n m : String} {f g : Nat} (_ : P.defs[f]? = some (readDef n f)) (_ : P.defs[g]? = some (changeDef m g)) {t : Tree Value} {d : Nat} {k : Key} (hf : Full d t) (_ : k.length = d) (v : Value)
    {env : List Value} {es es' : List Expr} {s s' : Site} {p p' : Pair} (_ : Obtains P env es [encTree t, encWay k] p) (_ : Obtains P env es' [encTree t, encWay k, v] p') :
    (∃ w, Computes P env (.call s f es) w (p + ⟨2 + 6 * d + (k.map fun i => bits i.val).sum, 0⟩)) ∧
    ∃ u, Full d u ∧ Computes P env (.call s' g es') (encTree u) (p' + ⟨34 * d + v.h + 4, 5 * d + 2⟩) := hf.elim
end LoomE3.TableShelf
"""),
    ("what 14 returns on any input is said by the program itself, all proofs mended", ["Shelf/Table/WholeRaw2.lean", "Shelf/Table/Typed.lean"], r"\b(rawMain|ordinaryReturned|returned_iff)\b", r"\g<1>0", """
namespace LoomE3.TableShelf
noncomputable def rawMain (x : Value) : Option Value := program.value 0 [x]
theorem ordinaryReturned {x v σ k o} (h : Runs program σ x k o) (hr : o.result=.returned v) : rawMain x=some v := (main_raw x).trans (ordinaryReturned0 h hr)
theorem returned_iff (x v : Value) : rawMain x=some v ↔ ∃ p, Returns program x v p ∧ ∀ q,Returns program x v q → q=p := by rw [rawMain, main_raw]; exact returned_iff0 x v
end LoomE3.TableShelf
"""),
    ("the price of 14 is called whatever it costs, all proofs mended", ["Shelf/Table/Typed.lean"], r"\b(totalPrice|typedReturns|typedAnyReturn)\b", r"\g<1>0", """
namespace LoomE3.TableShelf
open Table14 Classical
noncomputable def totalPrice (d : Nat) (xs : List (Key×Nat)) (ks : List Key) : Pair :=
  if h : ∃ p, Returns program (input d xs ks) (.nat ((ks.map fun j => lastNat 0 j xs).sum)) p then choose h else ⟨0, 0⟩
theorem totalPrice_is {d xs ks} (hx : ∀ kv∈xs, kv.1.length = d) (hk : ∀ j∈ks, j.length = d) : totalPrice d xs ks = totalPrice0 d xs ks := by
  have h := typedReturns0 d xs ks hx hk
  unfold totalPrice; split
  · next e => exact (Returns.unique (choose_spec e) h).2
  · next e => exact absurd ⟨_, h⟩ e
theorem typedReturns (d : Nat) (xs : List (Key×Nat)) (ks : List Key) (hx : ∀ kv∈xs, kv.1.length = d) (hk : ∀ j∈ks, j.length = d) :
    Returns program (input d xs ks) (.nat ((ks.map fun j => lastNat 0 j xs).sum)) (totalPrice d xs ks) := by
  rw [totalPrice_is hx hk]; exact typedReturns0 d xs ks hx hk
theorem typedAnyReturn {d xs ks σ k o v} (hx : ∀ kv∈xs, kv.1.length = d) (hk : ∀ j∈ks, j.length = d) (h : Runs program σ (input d xs ks) k o) (hr : o.result = .returned v) :
    v = .nat ((ks.map fun j => lastNat 0 j xs).sum) ∧ totalPrice d xs ks ≤ k ∧ total o.trace = totalPrice d xs ks := by
  rw [totalPrice_is hx hk]; exact typedAnyReturn0 hx hk h hr
end LoomE3.TableShelf
"""),
    ("the two definitions of 14 are those of the theorems under their old names only", "Shelf/Table/Copy.lean", '(.loc ⟨n, "found"⟩ 0)⟩', '(.loc ⟨"read", "found"⟩ 0)⟩'),
]


def faults(only=""):
    missed = 0
    chosen = [f for f in FAULTS if only in f[0]]
    if check(HERE, lambda x: None):              # else every fault would count as noticed
        print("this folder fails as it is, so no fault was tried")
        return 1
    for title, file, old, new, *more in chosen:
        with tempfile.TemporaryDirectory() as t:
            place = copy(Path(t), True)
            if isinstance(file, list):
                for name in file:
                    f = place / name
                    f.write_bytes((re.sub(old, new, f.read_text(encoding="utf-8")) + ("".join(more) if name == file[-1] else "")).encode("utf-8"))
            elif file in SHELF:                  # exchange the two operands of one comparison
                f = Path(t) / file
                doc = json.loads(f.read_text(encoding="utf-8"))
                d, s = SHELF[file]
                d = doc["program"]["definitions"][d]
                (d["sites"][s][2] if s else d["rules"]).reverse()
                f.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            else:
                f = place / file
                body = f.read_text(encoding="utf-8")
                assert old is None or body.count(old) == 1 or more, title
                f.write_bytes((body + new if old is None else body.replace(old, new) + "".join(more)).encode("utf-8"))
            said = []
            code = check(place, lambda x: said.extend(str(x).splitlines()))
            built = "mended" not in title or any(l.startswith("build: passed") for l in said)
            pins = []
            if "mended" in title and code:
                check(place, lambda x: pins.extend(str(x).splitlines()), ["--write"])
                built = built and pins[-1] == "audit: failed"
            good = not code if title.startswith("honest") else code and built
            missed += not good
            print(f"{'NOT BUILT, or the pins say nothing' if not built else 'passes' if not code else 'noticed'}{'' if good else ', WRONG'}: {title}: {(said or [''])[-1][:150]}", flush=True)
    print(f"{len(chosen) - missed} of {len(chosen)} as they should be")
    return 1 if missed or not chosen else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--faults" in sys.argv[1:]:
        return faults(*sys.argv[sys.argv.index("--faults") + 1:][:1])
    if "--fresh" not in sys.argv[1:]:
        return check(HERE)
    with tempfile.TemporaryDirectory() as t:
        return check(copy(Path(t), False))


if __name__ == "__main__":
    sys.exit(main())
