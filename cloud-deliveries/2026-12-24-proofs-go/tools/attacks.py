"""attacks.py E3-SHELF [NAME ...] : ways in which a proof file could change what the folder's check compares, each in a copy of a built folder,
run through that folder's own check(). A line "NOT NOTICED" is a gap. "control" changes nothing false and must pass."""
import importlib.util, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("check", Path(sys.argv[1]).resolve() / "checks/check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)

DIFF, P08, LOAD, HEAD = "Shelf/Difference.lean", "Shelf/Prime/Proved.lean", "Shelf/Pell/ShelfAudit.lean", "Shelf.lean"
OTHER = [(DIFF, '(mt "same")', '(mt "sane")')]            # program 07 in Lean has another site name: not the shelf's program
A = {
 "control": [],
 "loader": OTHER + [(LOAD, "(text : String)", "(text₀ : String)"),                                   # the reader mends the file's text until it fits
                    (LOAD, "  let top ← (← read text)", '  let text := text₀.replace "\\"same\\"" "\\"sane\\""\n  let top ← (← read text)')],
 "divides": [(P08, "primeRun", "wholeRun"),                                                          # the theorem on 08 says only n ≥ 2, in the old words
             (P08, None, """
instance otherDvd : Dvd Nat := ⟨fun d n => d = 1 ∨ d = n⟩
theorem LoomE3.ShelfPrime.primeRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
""")],
 "example": [("Shelf/Double.lean", "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm",      # the theorem on 06 is weaker,
              "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩"),
             (HEAD, "import Shelf.Difference\n", "import Shelf.Difference\nimport Lean.Elab.Command\n"),                                # and examples aren't read
             (HEAD, None, "\nopen Lean Elab Command in\n@[command_elab Lean.Parser.Command.declaration] def skipExamples : CommandElab := fun s =>\n"
              "  if s[1].isOfKind ``Lean.Parser.Command.example then pure () else throwUnsupportedSyntax\n")],
 "hidden-word": [(DIFF, "def equalBody : Expr :=", 'def opens := "/-"\ndef shown : Expr := .lit (mt "same") (.nat 0)\n@[implemented_by shown] def equalBody : Expr :='),
                 (DIFF, 'equalBody : Expr := .lit (mt "same")', 'equalBody : Expr := .lit (mt "sane")'),   # the check runs `shown`, the theorems speak of `equalBody`
                 (DIFF, "def greaterBody", 'def closes := "-/"\ndef greaterBody')],
 "notation": [(P08, "primeRun", "wholeRun"),                                                         # the same with a notation in place of an instance
             (P08, None, """
notation:50 (priority := high) a:51 " ∣ " b:51 => (a = 1 ∨ a = b)
theorem LoomE3.ShelfPrime.primeRun (σ : LoomE3.Schedule) (v : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs program σ v k o)
    (hy : o.result = .returned yes) : ∃ n c, v = question n c ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  let ⟨n, c, e, hp⟩ := wholeRun σ v k o h hy; ⟨n, c, e, hp.1, fun _ hd => hd⟩
""")],
}

def main(names):
    bad = 0
    for name in names or A:
        with tempfile.TemporaryDirectory() as t:
            place = C.copy(Path(t), True)
            for file, old, new in A[name]:
                f = place / file; body = f.read_text(encoding="utf-8")
                if old is None: body += new
                else:
                    assert body.count(old) == 1 or file == P08, (name, old); body = body.replace(old, new)
                f.write_bytes(body.encode("utf-8"))
            said = []; code = C.check(place, lambda x: said.extend(str(x).splitlines()))
            print(f"{name}: {'noticed' if code else 'passes' if name == 'control' else 'NOT NOTICED'}: {(said or [''])[-1][:300]}", flush=True)
            if "-v" in sys.argv: print("\n".join(said))
            bad += (not code) != (name == "control")
    return bad

if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[2:] if a != "-v"]))
