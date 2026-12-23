#!/usr/bin/env python3
"""faults.py TREE SCRATCH [N…]: this reader's own faults in E4. TREE is a checkout with PLACE.patch, both folders built. Each fault goes into a fresh
copy; then all checks of README.md run in their order (lake build, build.py, quotes, edition3, compare, later) and the first that stops is named.
A fault marked `says less` weakens a statement or a check and mends the proof, so that the text still builds."""
import shutil, subprocess, sys, time
from pathlib import Path
TREE, TOP = Path(sys.argv[1]), Path(sys.argv[2])
F = [
 ("definition: the table of the earlier rule starts at 2", [("LoomE4/Names/Old.lean", 'Old.lean" until old_step', 'Old.lean" until old_step reading "⟨1, D.keys, []⟩" as "⟨2, D.keys, []⟩"')]),
 ("says less: the k-th forming event of a program of edition 3 no longer pays its cost", [("LoomE4/Edition3/Record.lean", "∃ key, e.act = .formed key (.formed (i + 1)) ∧ e.base.cons = key.cost := by\n  refine Names.kth_forming_event D P.up σ x k i e ?_ h", "∃ key, e.act = .formed key (.formed (i + 1)) := by\n  refine (Names.kth_forming_event D P.up σ x k i e ?_ h).imp fun _ h => h.1")]),
 ("says less: the greatest width of an `and` is only a bound, not attained", [("LoomE4/Width.lean", "theorem andHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x &&& y) = min a b", "theorem andHi_attained {a b : Nat} (ha : 1 ≤ a) (hb : 1 ≤ b) : ∃ x y, bits x = a ∧ bits y = b ∧ bits (x &&& y) ≤ min a b"), ("LoomE4/Width.lean", "refine ⟨2 ^ (a + 1) - 1, 2 ^ (b + 1) - 1, bits_ones a, bits_ones b, ?_⟩\n  have := bits_ones (min a b)", "refine ⟨2 ^ (a + 1) - 1, 2 ^ (b + 1) - 1, bits_ones a, bits_ones b, Nat.le_of_eq ?_⟩\n  have := bits_ones (min a b)")]),
 ("says less: the certificate of a hopeless shift no longer reaches the price", [("LoomE4/Width.lean", "W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < (shlQuote x y).work := by", "W < 2 ^ (bits y - 1) := by\n  suffices h : W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < (shlQuote x y).work from h.1")]),
 ("says less: the names of a document of edition 3 are in order only if they were", [("LoomE4/Edition3/Record.lean", "    D.good P.up x = (decide (D.keys.map (·.2)).Nodup && decide (D.keys.map (·.1)).Nodup &&\n      (.empty :: .none :: x :: programLits P).all fun v => Names.inB D.keys (D.dress v)) := by\n  simp only [Catalogue.good, same_literals]", "    D.good P.up x = true → (decide (D.keys.map (·.2)).Nodup && decide (D.keys.map (·.1)).Nodup &&\n      (.empty :: .none :: x :: programLits P).all fun v => Names.inB D.keys (D.dress v)) = true := by\n  simp only [Catalogue.good, same_literals]; exact id")]),
 ("says less: Real.lean compares types but no values", [("LoomE4/Edition3/Real.lean", "| x, y => (x.value? (allowOpaque := true)).map f == (y.value? (allowOpaque := true)).map (norm env)", "| _, _ => true")]),
 ("a theorem that no list names is cut off a borrowed file", [("LoomE4/Allowance.lean", 'Allowance.lean"', 'Allowance.lean" until exact_allowance'), ("LoomE4/Refused.lean", "\nborrow", "\nborrow")]),
 ("a theorem that no list names is left out by `without`", [("LoomE4/Refused.lean", 'Refused.lean"', 'Refused.lean" without Behaves.one_construction_less')]),
 ("says less: a borrowed theorem loses a conjunct through `reading`", [("LoomE4/Refused.lean", 'Refused.lean"', 'Refused.lean" reading ": ∃ r, o.result = .cut r ∧ r.axis = .construction := by\n  obtain" as ": ∃ r, o.result = .cut r := by\n  suffices g : ∃ r, o.result = .cut r ∧ r.axis = .construction from g.imp fun _ h => h.1\n  obtain"')]),
 ("definition: `add` reads nothing in the size pass", [("LoomE4/Digits.lean", "| .add, x, y | .sub, x, y => ⟨some (columns (bits x) (bits y)), some", "| .add, x, y => ⟨none, some (columns (bits x) (bits y))⟩\n  | .sub, x, y => ⟨some (columns (bits x) (bits y)), some")]),
 ("definition: the event of a division lists the remainder's number first", [("LoomE4/Names/Run.lean", "| .divided q r a b c => [(.nat q, a), (.nat r, b), (.tuple [a, b], c)]", "| .divided q r a b c => [(.nat r, b), (.nat q, a), (.tuple [a, b], c)]")]),
 ("definition: quotient and remainder are exchanged in the event, not in the value", [("LoomE4/Names/Run.lean", "(.divided q r a.1 b.1 c.1, .ret", "(.divided r q a.1 b.1 c.1, .ret")]),
 ("definition: the product counts as an operation of edition 3", [("LoomE4/Edition3/Same.lean", "| .add | .sub | .compare => true", "| .add | .sub | .compare | .mul => true")]),
 ("definition: a wrong kind in `mul` has the row of `divmod`", [("LoomE4/Price.lean", "wrongQuote .mulWrongKind", "wrongQuote .divmodWrongKind")]),
 ("definition: a division's greatest construction is one too high for b = 1", [("LoomE4/Price.lean", "lo := if b = 1 then a + 4 else 5, hi := a + 4 }", "lo := if b = 1 then a + 4 else 5, hi := if b = 1 then a + 5 else a + 4 }")]),
 ("an axiom comes with a borrowed name, unused", [("../E3/LoomE3/Total.lean", "\nend LoomE3", "\naxiom spare : 0 = 1\n\nend LoomE3")]),
 ("a theorem that nothing uses and no list names is left out", [("LoomE4/Names/Compare.lean", 'Compare.lean"', 'Compare.lean" without any_two_rules')]),
 ("definition: the earlier rule says of a new value that it was interned", [("LoomE4/Names/Old.lean", 'Old.lean" until old_step', 'Old.lean" until old_step reading "false :: T.interned" as "true :: T.interned"')]),
]
pick = [int(a) for a in sys.argv[3:]] or range(1, len(F) + 1)
for n in pick:
    title, edits = F[n - 1]; began = time.time()
    shutil.rmtree(TOP, ignore_errors=True)
    for d in ("reference/lean/E3", "reference/lean/E4", "compiler/m2/editions/E3", "docs/spec/evaluator"): shutil.copytree(TREE / d, TOP / d, symlinks=True)
    (TOP / "reference/ocaml").mkdir(); shutil.copy(TREE / "reference/ocaml/PROGRAM-INPUT.md", TOP / "reference/ocaml")
    here = TOP / "reference/lean/E4"
    for file, a, b in edits:
        t = (here / file).read_text(); assert t.count(a) == 1, (n, file, t.count(a)); (here / file).write_text(t.replace(a, b))
    who, said = "NOBODY", ""
    for c in ("lake", "build", "quotes", "edition3", "compare", "later"):
        p = subprocess.run(["lake", "build"] if c == "lake" else [sys.executable, "-B", f"checks/{c}.py"], cwd=here, capture_output=True, text=True)
        if p.returncode:
            out = (p.stdout + p.stderr).split("\n"); who = c
            said = next((l for l in out if "error:" in l), next((l for l in out if l.startswith("  ")), out[0])).strip()[:170]; break
    print(f"{n:2} {'noticed by ' + who if who != 'NOBODY' else 'NOT NOTICED'}: {title} ({time.time() - began:.0f} s)\n      {said}", flush=True)
