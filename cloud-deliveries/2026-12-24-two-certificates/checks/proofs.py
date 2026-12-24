"""Wire the proofs of 23 and 24 into the folder of proofs: python3 proofs.py TREE (Shelf4/Back.lean, Refute and Squares are there already)."""
import sys, shutil
from pathlib import Path
root = Path(sys.argv[1]); H = root / "reference/lean/E4-shelf"
def change(f, *pairs):
    p = H / f; s = p.read_text(encoding="utf-8")
    for a, b in pairs: assert s.count(a) == 1, (f, s.count(a), a); s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
change("Shelf4.lean", ("import Shelf4.Signed.Example\n", "import Shelf4.Refute.Proved\nimport Shelf4.Squares.Proved\nimport Shelf4.Signed.Example\n"))
change("checks/check.py", ('"22-circuits": ("lt", "s1")}', '"22-circuits": ("lt", "s1"),\n       "23-refutation": ("follows", "s5"), "24-never-negative": ("place", "s1")}'),
 ('    ("the file for negative numbers exchanges two operands"', '''    ("the program of 23 in Lean has an or for the and", "Shelf4/Refute/Program.lean", ".band", ".bor", ""),
    ("the theorem on 23 speaks only of runs that nobody interrupts, all proofs mended", "Shelf4/Refute/Proved.lean", "refutationRun", "refutationRun0", """
theorem LoomE4.Refute.refutationRun {σ : LoomE4.Schedule} {x : LoomE4.Value} {g : LoomE4.Pair} {o : LoomE4.Outcome} (h : LoomE4.Runs program σ x g o)
    (hr : o.result = .returned (.nat 1)) (_ : σ = none) : ∃ F steps, x = input F steps ∧ NoSolution F := refutationRun0 h hr
"""),
    ("in 23 only a formula with one clause or none has no solution, all proofs mended", "Shelf4/Refute/Meaning.lean", [
        ("Shelf4/Refute/Meaning.lean", "def NoSolution (F : List Clause) : Prop := ¬", "def NoSolution (F : List Clause) : Prop := F.length ≤ 1 → ¬"),
        ("Shelf4/Refute/Proved.lean", "by rw [input, hF], fun ⟨a, ha⟩", "by rw [input, hF], fun _ ⟨a, ha⟩")], None),
    ("the program of 24 in Lean shifts the wrong way", "Shelf4/Squares/Program.lean", ".shl", ".shr", ""),
    ("24 speaks of whole numbers only, all proofs mended", "Shelf4/Squares/Proved.lean", "neverNegative", "neverNegative0", """
theorem LoomE4.Squares.neverNegative {σ : LoomE4.Schedule} {h s : Nat} {P : Poly} {W : LoomE4.Value} {g : LoomE4.Pair} {o : LoomE4.Outcome}
    (hrun : LoomE4.Runs program σ (.tuple [.nat h, .nat s, polyVal P, W]) g o) (hr : o.result = .returned (.nat 1)) (y : Nat → Int) : 0 ≤ eval y P := neverNegative0 hrun hr y
"""),
    ("the file for negative numbers exchanges two operands"'''))
AUDIT = '''
/-! 23. A clause is a pair of numbers: digit v of the first says that variable v stands in it, digit v of the second that its negation does. -/
section
open LoomE4.Refute
/-- One of its literals is true if variable v has the value a v. -/
def clauseHolds (a : Nat → Bool) (c : Nat × Nat) : Prop := (∃ v, c.1.testBit v = true ∧ a v = true) ∨ ∃ v, c.2.testBit v = true ∧ a v = false
example (σ : Schedule) (x : Value) (g : Pair) (o : Outcome) (h : Runs LoomE4.Refute.program σ x g o) (hr : o.result = .returned (.nat 1)) :
    ∃ (F : List (Nat × Nat)) (steps : List Value), x = .tuple [.nat F.length, .tuple (F.map (fun c => .tuple [.nat c.1, .nat c.2]) ++ steps)] ∧
      ¬ ∃ a : Nat → Bool, ∀ c, c ∈ F → clauseHolds a c := refutationRun h hr
/-- What a right step is: supposed that p are false and q true, each clause named leaves one literal, which then holds, until one leaves none. -/
example (T : List (Nat × Nat)) (k p q : Nat) : ¬ Follows T k [] p q := id
example (T : List (Nat × Nat)) (k i p q : Nat) (hs : List Nat) : Follows T k (i :: hs) p q ↔ i < k ∧ ∃ d e, T[i]? = some (d, e) ∧
    (d ^^^ (d &&& p) = 0 ∧ e ^^^ (e &&& q) = 0 ∨
     d ^^^ (d &&& p) = 0 ∧ e ^^^ (e &&& q) ≠ 0 ∧ (e ^^^ (e &&& q)) &&& ((e ^^^ (e &&& q)) - 1) = 0 ∧ Follows T k hs (p ||| (e ^^^ (e &&& q))) q ∨
     d ^^^ (d &&& p) ≠ 0 ∧ e ^^^ (e &&& q) = 0 ∧ (d ^^^ (d &&& p)) &&& ((d ^^^ (d &&& p)) - 1) = 0 ∧ Follows T k hs p (q ||| (d ^^^ (d &&& p)))) := Iff.rfl
example (T : List (Nat × Nat)) (c : Nat × Nat) (hs : List Nat) (S : List ((Nat × Nat) × List Nat)) :
    Right T ((c, hs) :: S) ↔ Follows T T.length hs c.1 c.2 ∧ (c = (0, 0) ∨ Right (T ++ [c]) S) := Iff.rfl
/-- The formula, and after it each step as its clause with the numbers behind it. -/
def refuteInput (F : List (Nat × Nat)) (S : List ((Nat × Nat) × List Nat)) : Value :=
  .tuple [.nat F.length, .tuple (F.map (fun c => .tuple [.nat c.1, .nat c.2]) ++ S.map fun s => .tuple (.nat s.1.1 :: .nat s.1.2 :: s.2.map .nat))]
example (F : List (Nat × Nat)) (S : List ((Nat × Nat) × List Nat)) (h : Right F S) : ∃ p, Returns LoomE4.Refute.program (refuteInput F S) (.nat 1) p := accepted h
example (F : List (Nat × Nat)) (S : List ((Nat × Nat) × List Nat)) : LoomE4.Refute.program.enters none (refuteInput F S) = true := enters F S
end

/-! 24. A polynomial is a list of terms (a, b, e): a − b times the product of the variables i, each to the power eᵢ. -/
section
open LoomE4.Squares
attribute [local instance] Lean.Grind.Semiring.natCast
def terms (p : List (Nat × Nat × List Nat)) : Value := .tuple (p.map fun u => .tuple [.nat u.1, .nat u.2.1, .tuple (u.2.2.map .nat)])
def squaresInput (h s : Nat) (P : List (Nat × Nat × List Nat)) (W : List (Nat × List (Nat × Nat × List Nat))) : Value :=
  .tuple [.nat h, .nat s, terms P, .tuple (W.map fun r => .tuple [.nat r.1, .nat 0, terms r.2])]
section
variable {R : Type} [Lean.Grind.CommRing R] (y : Nat → R)
example (i : Nat) : mono y i [] = 1 := rfl
example (i n : Nat) (e : List Nat) : mono y i (n :: e) = y i ^ n * mono y (i + 1) e := rfl
example : eval y [] = 0 := rfl
example (a b : Nat) (e : List Nat) (p : List (Nat × Nat × List Nat)) : eval y ((a, b, e) :: p) = ((a : R) - (b : R)) * mono y 0 e + eval y p := rfl
example : sumSquares y [] = 0 := rfl
example (w : Nat) (q : List (Nat × Nat × List Nat)) (W : List (Nat × List (Nat × Nat × List Nat))) : sumSquares y ((w, q) :: W) = (w : R) * (eval y q * eval y q) + sumSquares y W := rfl
end
example (σ : Schedule) (x : Value) (g : Pair) (o : Outcome) (h : Runs LoomE4.Squares.program σ x g o) (hr : o.result = .returned (.nat 1)) :
    ∃ m s P W, x = squaresInput m s P W ∧ ∀ (R : Type) [Lean.Grind.CommRing R] (y : Nat → R), eval y P = sumSquares y W :=
  let ⟨m, s, P, W, hx, hp⟩ := squaresRun h hr; ⟨m, s, P, W, hx, fun _ _ y => hp y⟩
/-- Never negative at fractions, and in every ordered ring; the real numbers are one. -/
example (σ : Schedule) (m s : Nat) (P : List (Nat × Nat × List Nat)) (W : Value) (g : Pair) (o : Outcome) (h : Runs LoomE4.Squares.program σ (.tuple [.nat m, .nat s, terms P, W]) g o)
    (hr : o.result = .returned (.nat 1)) (y : Nat → Rat) : 0 ≤ eval y P := neverNegative h hr y
example (σ : Schedule) (m s : Nat) (P : List (Nat × Nat × List Nat)) (W : Value) (g : Pair) (o : Outcome) (h : Runs LoomE4.Squares.program σ (.tuple [.nat m, .nat s, terms P, W]) g o)
    (hr : o.result = .returned (.nat 1)) (R : Type) [Lean.Grind.CommRing R] [LE R] [LT R] [Std.LawfulOrderLT R] [Std.IsLinearOrder R] [Lean.Grind.OrderedRing R] (y : Nat → R) :
    0 ≤ eval y P := neverNegative h hr y
/-- If the sum is right at the whole numbers, some two sizes and some allowance get the 1. -/
example (P : List (Nat × Nat × List Nat)) (W : List (Nat × List (Nat × Nat × List Nat))) (h : ∀ y : Nat → Int, eval y P = sumSquares y W) :
    ∃ m s p, Returns LoomE4.Squares.program (squaresInput m s P W) (.nat 1) p :=
  let ⟨m, s, h0, h1, h2, h3⟩ := sizes P W; let ⟨p, hp⟩ := accepted h0 h1 h2 h3 h; ⟨m, s, p, hp⟩
example (m s : Nat) (P : List (Nat × Nat × List Nat)) (W : List (Nat × List (Nat × Nat × List Nat))) : LoomE4.Squares.program.enters none (squaresInput m s P W) = true := enters m s P W
end

/-- Is the file in data the program of edition 4 that the theorems speak of? -/
'''
change("checks/Audit.lean", ("\n/-- Is the file in data the program of edition 4 that the theorems speak of? -/\n", AUDIT),
 ('  same4 "22-circuits" LoomE4.Circuits.program\n', '  same4 "22-circuits" LoomE4.Circuits.program\n  same4 "23-refutation" LoomE4.Refute.program\n  same4 "24-never-negative" LoomE4.Squares.program\n'),
 ("  /- 22 -/ ", "  /- 23 -/ `LoomE4.Refute.refutationRun, `LoomE4.Refute.accepted, `LoomE4.Refute.enters,\n  /- 24 -/ `LoomE4.Squares.squaresRun, `LoomE4.Squares.neverNegative, `LoomE4.Squares.accepted, `LoomE4.Squares.sizes, `LoomE4.Squares.enters,\n  /- 22 -/ "))
change("README.md", ("the answers of fifteen programs mean: five that both editions run, and ten written for", "the answers of seventeen programs mean: five that both editions run, and twelve written for"),
 ("Of the ten, three are programs of edition 3 written anew", "Of the twelve, three are programs of edition 3 written anew"), ("Seven are written for edition 4 alone:", "Nine are written for edition 4 alone:"),
 ("- 22, do two circuits agree on every input: `data/22-circuits.json`\n", "- 22, do two circuits agree on every input: `data/22-circuits.json`\n- 23, conditions that no choice of true and false satisfies: `data/23-refutation.json`\n- 24, a polynomial is a sum of squares, so never negative: `data/24-never-negative.json`\n"),
 ("If the shelf has one of these seven programs", "If the shelf has one of these nine programs"),
 ("| negative numbers | `add_value` and nine more", "| 23 | `refutationRun`, `accepted` | [Shelf4/Refute/Proved.lean](Shelf4/Refute/Proved.lean) |\n| 24 | `squaresRun`, `neverNegative`, `accepted` | [Shelf4/Squares/Proved.lean](Shelf4/Squares/Proved.lean) |\n| negative numbers | `add_value` and nine more"),
 ("**Negative numbers.** z is written", """**Program 23.** The input is ⟨m, T⟩. The first m entries of T are the *clauses*, pairs ⟨p, q⟩ of numbers: digit v of p says that variable v stands in the clause, digit v of q that its negation does. The entries after them are the steps, each a clause with the numbers of earlier entries. A clause *holds* for a choice of true and false if one of its literals is true.

- If a run returns 1, then the input has this form, and no choice makes all m clauses hold (`Refute.refutationRun`). This holds for every input, allowance and schedule; about the steps nothing is assumed.
- If the steps are right, the program returns 1 at some price, without a schedule (`accepted`; `Right` in `Shelf4/Refute/Proved.lean` says what right steps are). The edition lets every input of this form in (`enters`).

**Program 24.** The input is ⟨h, s, P, W⟩: two sizes, a polynomial with whole coefficients, and a list of weights and polynomials.

- If a run returns 1, then the input has this form, no weight is negative, and P = Σ w · q² at every point of every commutative ring (`Squares.squaresRun`). So P is never negative at any point of an ordered ring (`neverNegative`), which the whole numbers, the fractions and the real numbers are. Lean's core has no real numbers; that they are an ordered ring isn't proved here. For every input, allowance and schedule; about h and s nothing is assumed.
- If P = Σ w · q² at all whole numbers, there are sizes for which the program returns 1 at some price, without a schedule (`accepted`, `sizes`). The edition lets every input of this form in (`enters`).
- The program evaluates both sides at one point only, a power of two for each variable. That this is enough is `agree` in `Shelf4/Squares/Meaning.lean`, without Loom.

**Negative numbers.** z is written"""),
 ("which fault of the input the answers 2 to 5 of 21 stand for,", "which fault of the input the answers 2 to 5 of 21, ⟨k⟩ of 23, and 0, 2, 3 and 4 of 24 stand for,"),
 ("how dear 18 to 22 are, but for right evidence of 21", "how dear 18 to 24 are, but for right evidence of 21; that conditions without a solution always have right steps"),
 ("| `Shelf4/Signed` | negative numbers", "| `Shelf4/Back.lean` | from an answer back to an input of any kind, for 23 and 24 |\n| `Shelf4/Refute`, `Shelf4/Squares` | programs 23 and 24: `Meaning.lean` without Loom, then the program and its proof |\n| `Shelf4/Signed` | negative numbers"),
 ("08, 10, 13 and 16 to 22 of the shelf", "08, 10, 13 and 16 to 24 of the shelf"))
for n in ("23-refutation", "24-never-negative"): shutil.copy(root / f"examples/{n}/program.json", H / f"data/{n}.json")
