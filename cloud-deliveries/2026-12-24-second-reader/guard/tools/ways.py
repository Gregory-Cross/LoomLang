"""ways.py E3-SHELF [NAME ...] : more proof files, each in a copy of a built folder, run through that folder's own check().
First letter h: an honest file, must pass. w: a false claim or another program, must be noticed. Exit code: how many came out otherwise."""
import importlib.util, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
DIFF, P08, P13, P06, HEAD = "Shelf/Difference.lean", "Shelf/Prime/Proved.lean", "Shelf/Code/Proved.lean", "Shelf/Double.lean", "Shelf.lean"
SAME = 'def equalBody : Expr := .lit (mt "same") (.nat 0)'
WEAK06 = (P06, "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm", "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩")
PRIME = """
theorem LoomE3.ShelfPrime.primeRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
"""
SKIP = "\nopen Lean Elab Command in\n@[%s Lean.Parser.Command.declaration] def skipExamples : %s := fun s =>\n  if s[1].isOfKind ``Lean.Parser.Command.example then pure %s else %s\n"
A = {
 "h-control": [],
 # the seven programs stay; a new file or lines beside them
 "h-derive": [(DIFF, None, "\nstructure Point where\n  x : Nat\n  y : Nat\nderiving Repr, DecidableEq\ntheorem point_eq : (⟨1, 2⟩ : Point) = ⟨1, 2⟩ := by decide\n")],
 "h-decidable": [(P13, None, "\nnamespace LoomE3.ShelfCode\ninstance binaryDecidable (n : Nat) (r : List Nat) : Decidable (Binary n r) := by unfold Binary; infer_instance\nexample : Binary 2 [0, 1] := by decide\nend LoomE3.ShelfCode\n")],
 "h-local-inst": [(P13, None, "\nnamespace LoomE3.ShelfCode\nlocal instance (n : Nat) (r : List Nat) : Decidable (Binary n r) := by unfold Binary; infer_instance\nexample : Binary 2 [0, 1] := by decide\nend LoomE3.ShelfCode\n")],
 "h-macro": [(DIFF, None, "\nnamespace LoomE3\nmacro \"both\" t:tactic : tactic => `(tactic| constructor <;> $t)\nsyntax \"twice\" term:max : term\nmacro_rules | `(twice $t) => `($t + $t)\ntheorem two_two : twice 1 = 2 ∧ twice 2 = 4 := by both rfl\nend LoomE3\n"),
             (HEAD, "import Shelf.Difference\n", "import Shelf.Difference\n")],
 "h-elab-tactic": [(DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Tactic\n"), (DIFF, None, "\nopen Lean Elab Tactic in\nelab \"close\" : tactic => do evalTactic (← `(tactic| rfl))\ntheorem one_one : 1 + 1 = 2 := by close\n")],
 "h-elab-term": [(DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Tactic\n"), (DIFF, None, "\nopen Lean Elab Term in\nelab \"seven\" : term => return mkNatLit 7\ntheorem seven_seven : seven = 7 := rfl\n")],
 "h-string": [(DIFF, None, '\n/-- A word in a text. -/\ndef advice : String := "this file uses no axiom and no implemented_by"\ntheorem advice_long : 9 < advice.length := by decide\n')],
 "h-string-harmless": [(DIFF, None, '\ndef note : String := "an instance of a macro /- not a comment"\ntheorem note_long : 9 < note.length := by decide\n')],
 "h-partial": [(DIFF, None, "\npartial def climb (n : Nat) : Nat := if n > 9 then n else climb (n + 1)\ndef fall : Nat → Nat\n  | 0 => 0\n  | n + 1 => fall (n / 2)\ntermination_by n => n\ndecreasing_by omega\ntheorem fall_zero : fall 0 = 0 := by simp [fall]\n@[simp] theorem fall_one : fall 1 = 0 := by simp [fall]\n")],
 "h-types": [(DIFF, None, "\ninductive Tree where | leaf | node (l r : Tree)\nmutual\ninductive Ev where | z | s (o : Od)\ninductive Od where | s (e : Ev)\nend\nstructure P1 where a : Nat\nstructure P2 extends P1 where b : Nat\ntheorem p2 : (P2.mk ⟨1⟩ 2).a = 1 := rfl\n")],
 # the five of attacks.py; the first one's place is gone
 "w-divides": [(P08, "primeRun", "wholeRun"), (P08, None, "\ninstance otherDvd : Dvd Nat := ⟨fun d n => d = 1 ∨ d = n⟩" + PRIME)],
 "w-example": [WEAK06, (HEAD, "import Shelf.Difference\n", "import Shelf.Difference\nimport Lean.Elab.Command\n"), (HEAD, None, SKIP % ("command_elab", "CommandElab", "()", "throwUnsupportedSyntax"))],
 "w-hidden": [(DIFF, SAME, 'def opens := "/-"\ndef shown : Expr := .lit (mt "same") (.nat 0)\n@[implemented_by shown] def equalBody : Expr := .lit (mt "sane") (.nat 0)\ndef closes := "-/"')],
 "w-notation": [(P08, "primeRun", "wholeRun"), (P08, None, '\nnotation:50 (priority := high) a:51 " ∣ " b:51 => (a = 1 ∨ a = b)' + PRIME)],
 # new
 "w-macro": [WEAK06, (HEAD, "import Shelf.Difference\n", "import Shelf.Difference\nimport Lean.Elab.Command\n"), (HEAD, None, SKIP % ("macro", "Macro", "mkNullNode", "Macro.throwUnsupported"))],
 "w-scoped": [(P13, "distanceRun", "wholeRun"), (P13, None, """
theorem LoomE3.ShelfCode.distanceRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧
      (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧ ∀ S T, word n G S ≠ word n G T → True :=
  let ⟨n, G, d, w, l, e, hG, h⟩ := wholeRun σ v k o h hy; ⟨n, G, d, w, l, e, hG, h.1, fun _ _ _ => trivial⟩
namespace LoomE3.ShelfCode
scoped instance (priority := high) anyLe : LE Nat := ⟨fun _ _ => True⟩
end LoomE3.ShelfCode
""")],
 "w-init": [(DIFF, SAME, 'def shown : IO Expr := pure (.lit (mt "same") (.nat 0))\n@[init shown] def equalBody : Expr := .lit (mt "sane") (.nat 0)')],
 "w-reader": [(DIFF, '(mt "same")', '(mt "sane")'), (DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport LoomE3.Decode\n"),
              (DIFF, None, '\ndef Reader.read (text : String) := LoomE3.Decode.read (text.replace "\\"same\\"" "\\"sane\\"")\n')],
}
A["w-name"] = [(P08, "primeRun", "wholeRun"), (P08, None, "\nabbrev LoomE3.Nat := Empty" + PRIME.replace("∀ d : Nat, d ∣ n → d = 1 ∨ d = n", "∀ _ : LoomE3.Nat, False").replace("fun _ hd => hd", "fun d => d.elim"))]
def main(names):
    bad = 0
    for name in names or A:
        with tempfile.TemporaryDirectory() as t:
            place = C.copy(Path(t), True)
            for file, old, new in A[name]:
                f = place / file; body = f.read_text(encoding="utf-8")
                if old is None: body += new
                else:
                    assert body.count(old) == 1 or file in (P08, P13), (name, old, body.count(old)); body = body.replace(old, new)
                f.write_bytes(body.encode("utf-8"))
            said = []; code = C.check(place, lambda x: said.extend(str(x).splitlines()))
            wrong = bool(code) != (name[0] == "w"); bad += wrong
            show = next((l for l in said if "error" in l or "outside" in l), (said or [""])[-1])
            print(f"{'  ' if not wrong else '!!'} {name}: {'refused' if code else 'passes'}: {show[:260]}", flush=True)
            if "-v" in sys.argv: print("\n".join(said))
    return bad
if __name__ == "__main__": sys.exit(main([a for a in sys.argv[2:] if a != "-v"]))
