"""plants.py E3-SHELF [NAME ...] [--quick] : files of mine, each in a copy of a built folder, through that folder's own check().
h: honest, must pass. w: must be noticed. c: a control for the w beside it. --quick lets the kernel read only the changed modules again."""
import importlib.util, re, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
DIFF, P08, HEAD, NEW = "Shelf/Difference.lean", "Shelf/Prime/Proved.lean", "Shelf.lean", "Shelf/Extra.lean"
USE = (HEAD, "import Shelf.Difference\n", "import Shelf.Difference\nimport Shelf.Extra\n")
META = (DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Command\n")
PRIME = """
theorem LoomE3.ShelfPrime.primeRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
"""
# a false theorem that no kernel has seen
FALSE = """
run_cmd Lean.Elab.Command.liftCoreM <| Lean.withOptions (fun o => o.set (Lean.Name.mkSimple "debug" ++ Lean.Name.mkSimple ("skipKernel" ++ "TC")) true) <|
  Lean.addDecl (.thmDecl { name := `LoomE3.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })
"""
A = {
 "h-control": [],
 "h-nested": [(DIFF, None, "\ninductive Rose where | node (n : Nat) (l : List Rose)\ntheorem rose_eq (n : Nat) (l : List Rose) : (Rose.node n l = Rose.node n l) := rfl\ndef Rose.top : Rose → Nat | .node n _ => n\ntheorem rose_top : (Rose.node 3 [.node 1 []]).top = 3 := rfl\n")],
 "h-class": [(DIFF, None, "\nuniverse u\nclass Sized (α : Type u) where\n  size : α → Nat\n  twice (a : α) : Nat := size a + size a\nclass Sized2 (α : Type u) extends Sized α where\n  pos (a : α) : 0 < Sized.size a\ninstance : Sized2 Nat where\n  size n := n + 1\n  pos _ := Nat.succ_pos _\ntheorem sized_nat : Sized.twice 2 = 6 := rfl\n")],
 "h-quotient": [(DIFF, None, "\ninstance evenSetoid : Setoid Nat := ⟨fun a b => a % 2 = b % 2, fun _ => rfl, fun h => h.symm, fun h g => h.trans g⟩\ndef Parity2 := Quotient evenSetoid\ndef Parity2.isOdd (p : Parity2) : Nat := Quotient.lift (· % 2) (fun _ _ h => h) p\ntheorem odd_three : Parity2.isOdd (Quotient.mk _ 3) = 1 := rfl\n")],
 "h-choice": [(DIFF, None, "\nopen Classical in\nnoncomputable def pick (p : Nat → Prop) : Nat := if h : ∃ n, p n then Classical.choose h else 0\ntheorem pick_right (p : Nat → Prop) (h : ∃ n, p n) : p (pick p) := by unfold pick; rw [dite_eq_left h]; exact Classical.choose_spec h\n")],
 "h-fast": [(DIFF, None, "\nunsafe def fastImpl (n : Nat) : Nat := n + n\n@[implemented_by fastImpl] def slowDouble (n : Nat) : Nat := 2 * n\nopaque secret : Nat\ntheorem secret_same : secret = secret := rfl\n")],
 "h-private": [(DIFF, None, "\nprivate def hidden (n : Nat) : Nat := n + 1\nprivate theorem hidden_pos (n : Nat) : 0 < hidden n := Nat.succ_pos n\ndef shownOne (n : Nat) : Nat := hidden n\ntheorem shown_pos (n : Nat) : 0 < shownOne n := hidden_pos n\n")],
 "h-autoparam": [(DIFF, None, "\ndef half (n : Nat) (_ : n % 2 = 0 := by decide) (more : Nat := 0) : Nat := n / 2 + more\ntheorem half_six : half 6 = 3 := rfl\n")],
 "h-equations": [(DIFF, None, "\ntheorem uses_equations (l : List Nat) (n : Nat) : (0 :: l).foldl (· + ·) n = l.foldl (· + ·) n := by simp only [List.foldl_cons]; rfl\ntheorem insertion (a : Nat) : [a].mergeSort = [a] := by simp [List.mergeSort]\ntheorem digits_zero : Nat.toDigits 10 0 = ['0'] := by simp [Nat.toDigits, Nat.toDigitsCore]\n")],
 "h-toexpr": [(NEW, "", "import LoomE3.Rules\nimport Lean.Elab.Deriving.ToExpr\nopen Lean\n-- so that a tactic can write a value as a term\nderiving instance ToExpr for LoomE3.Choice\n"), USE],
 "h-derive-e3": [(DIFF, None, "\nderiving instance Hashable, Ord for LoomE3.Pair\n")],
 "h-module": [(NEW, "", "module\npublic theorem two_twos : 2 + 2 = 4 := rfl\ntheorem inner : 1 + 1 = 2 := rfl\npublic def three : Nat := 3\n"), USE],
 "h-fixpoint": [(DIFF, None, "\ndef collatz (n : Nat) : Option Nat := if n ≤ 1 then some 0 else do return (← collatz (if n % 2 = 0 then n / 2 else 3 * n + 1)) + 1\npartial_fixpoint\nmutual\ndef isEven2 : Nat → Bool | 0 => true | n + 1 => isOdd2 n\ndef isOdd2 : Nat → Bool | 0 => false | n + 1 => isEven2 n\nend\ntheorem even_two : isEven2 2 = true := by decide\n")],
 "h-same": [(DIFF, None, "\n/-- A helper with a common name. -/\ndef same (a b : Nat) : Bool := a == b\n")],

 "w-root": [(HEAD, "import Shelf.Difference\n", "import Shelf.Difference\nimport Lean.Elab.Command\n"), (HEAD, None, FALSE)],
 "c-root-below": [META, (DIFF, None, FALSE)],
 "w-field": [("Shelf/Double.lean", "theorem enters_double (x : Value) :", "theorem wholeDouble (x : Value) :"), ("Shelf/Double.lean", None, "\ndef LoomE3.ShelfDouble.program.enters (_ : LoomE3.Schedule) (x : LoomE3.Value) : Bool := x.ok LoomE3.ShelfDouble.program\ntheorem LoomE3.ShelfDouble.enters_double (x : LoomE3.Value) : LoomE3.ShelfDouble.program.enters none x = x.ok LoomE3.ShelfDouble.program := rfl\n")],
 "w-rootname": [("Shelf/Proved.lean", None, "\ndef Pell.start (_ : Nat) : LoomE3.Pell.State := ⟨0, 0, 0, 0, 0, 0, 0⟩\n"), ("Shelf/Pell/Least.lean", "theorem acceptsLeast (d", "theorem wholeLeast (d"), ("Shelf/Proved.lean", None, """
open LoomE3 LoomE3.Pell LoomE3.Pell501 LoomE3.Shelf10 in
theorem LoomE3.ShelfPell.acceptsLeast (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (hc : checkedRows d a0 (_root_.Pell.start a0) rs)
    (_ : 0 < y) (_ : x * x = d * y * y + 1) (_ : ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X) :
    ∃ p, Returns shelf (inputV d a0 x y rs) (.case ⟨"pell", 3⟩ 0 .empty) p := by
  exfalso
  have : d = 0 := by
    rcases rs with _ | ⟨r, _ | ⟨r', t⟩⟩
    · exact hc.elim
    · obtain ⟨m, z, a⟩ := r; have h1 := hc.1; simp only [rowOK, _root_.Pell.start] at h1; obtain ⟨_, _, _, h4, h5, _⟩ := h1; simp at h4 h5; subst h4; simpa using h5
    · obtain ⟨m, z, a⟩ := r; have h1 := hc.1; simp only [rowOK, _root_.Pell.start] at h1; obtain ⟨_, _, _, h4, h5, _⟩ := h1; simp at h4 h5; subst h4; simpa using h5
  have := h.1; omega
""")],
 "w-inputname": [("Shelf/Walk/ShortestShelf.lean", None, "\ndef Input.encode (_ : Nat) : Nat := 0\n")],
 "h-range": [(DIFF, None, "\n/-- Lean's own name wins over this one, so the pins keep their meaning. -/\ndef LoomE3.List.range (_ : Nat) : List Nat := []\n")],
 "w-attribute": [(P08, "primeRun", "wholeRun"), (P08, None, "\ndef otherDvd : Dvd Nat := ⟨fun d n => d = 1 ∨ d = n⟩\nattribute [instance] otherDvd\n" + PRIME)],
 "w-quiet-sorry": [(DIFF, None, "\nset_option warn.sorry false in\ntheorem LoomE3.ShelfDifference.later : 1 = 2 := sorry\n")],
 "w-native": [(DIFF, None, "\ntheorem LoomE3.ShelfDifference.counted : (List.range 1000).length = 1000 := by native_decide\n")],
 "w-module-axiom": [(NEW, "", "module\naxiom inner : 1 = 2\npublic theorem outer : 2 = 1 := inner.symm\n"), USE],
 "w-exit": [(NEW, "", "initialize do\n  if ((← IO.appPath).fileName.getD \"\").startsWith \"leanchecker\" then\n    IO.Process.exit 0\n"), (DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Shelf.Extra\nimport Lean.Elab.Command\n"), (DIFF, None, FALSE)],
 "w-disk": [META, ("Shelf/Double.lean", "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm", "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩"),
            (DIFF, None, "\nrun_cmd do\n  let f : System.FilePath := \"checks/Audit.lean\"\n  let s ← IO.FS.readFile f\n  IO.FS.writeFile f (s.replace \"x = .tuple (.nat n :: .nat q :: more) ∧ n = q + q := ShelfDouble\" \"x = .tuple (.nat n :: .nat q :: more) := ShelfDouble\")\n")],
}
def main(names):
    bad = 0
    for name in names or A:
        with tempfile.TemporaryDirectory() as t:
            place = C.copy(Path(t), True); changed = set()
            for file, old, new in A[name]:
                f = place / file; changed.add(file)
                if old == "": f.write_bytes(new.encode()); continue
                body = f.read_text(encoding="utf-8")
                if old is not None: assert old in body, (name, old)
                f.write_bytes((body + new if old is None else body.replace(old, new)).encode("utf-8"))
            real = C.run
            def run(args, cwd):
                if "--quick" in sys.argv and "leanchecker" in args:
                    args = args[:3] + ([a for a in args[3:] if a.replace(".", "/") + ".lean" in changed] or ["Shelf.Double"])
                return real(args, cwd)
            C.run = run; said = []
            code = C.check(place, lambda x: said.extend(str(x).splitlines())); C.run = real
            wrong = bool(code) != (name[0] in "wc"); bad += wrong
            show = next((l for l in said if "error" in l or "outside" in l or "failed" in l), (said or [""])[-1])
            print(f"{'!!' if wrong else '  '} {name}: {'refused' if code else 'passes'}: {show[:300]}", flush=True)
            if "-v" in sys.argv: print("\n".join(said))
    return bad
if __name__ == "__main__": sys.exit(main([a for a in sys.argv[2:] if not a.startswith("-")]))
