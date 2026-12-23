import Proved.General
/-
The remainder by two, by a program that calls itself.

    parity(n) = case compare(n, 1) of order { 0 => 0 ; 1 => 1 ; else => parity(sub(n, 2)) }

SOURCE: program, definitions and the statements `admitted`, `computes`, `correct`, `workShort` and
`constructionShort` are those of dot-deliveries/2026-12-23-DOT-0352-A-PROGRAM-PROVED-FOR-EVERY-INPUT
(STATEMENTS.md and Parity.lean on the branch dot/0352-a-program-proved-for-every-input), word for word. Its proofs of
`admitted`, `computes`, `correct` and of the positivity lemmas passed as drafted; those of `testPrice_C`,
`workShort` and `constructionShort` did not and are mended here. What follows after `Stronger statements` is new.
-/
namespace LoomE3.Parity

def at_ (o : String) : Site := ⟨"parity",o⟩
def branch : Expr :=
  .call (at_ "rec") 0 [.prim (at_ "sub") .sub
    (.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 2))]
def body : Expr :=
  .caseOf (at_ "test")
    (.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "one") (.nat 1)))
    order [(0,.lit (at_ "zero") (.nat 0)),(1,.lit (at_ "oneBase") (.nat 1))]
    (some branch)
def program : Program := ⟨[], [⟨"parity",1,.plain body⟩],0⟩
theorem admitted : program.admitted = true := by decide

def testPrice (n : Nat) : Pair := localQuote.price + literalQuote.price + (compareQuote n 1).price
def stepPrice (n : Nat) : Pair := localQuote.price + literalQuote.price + (subQuote n 2).price + callQuote.price
def price : Nat → Pair
  | 0 => testPrice 0 + literalQuote.price
  | 1 => testPrice 1 + literalQuote.price
  | n+2 => testPrice (n+2) + (stepPrice (n+2) + price n)
def fullPrice (n : Nat) : Pair := entryQuote.price + price n

/-! ## The frozen statements -/

theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by omega

theorem computes (n : Nat) : Computes program [.nat n] body (.nat (n % 2)) (price n) := by
  match n with
  | 0 => exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit
  | 1 => exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit
  | n+2 =>
    rw [mod_step n]
    exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl
      (computes_call (obtains_one (computes_sub (computes_loc rfl) computes_lit)) rfl rfl (computes n))
termination_by n

theorem correct (n : Nat) :
    Price program none (.nat n) (fullPrice n) ∧
    ∀ k o, Runs program none (.nat n) k o → fullPrice n ≤ k →
      o.result = .returned (.nat (n % 2)) ∧ total o.trace = fullPrice n :=
  program_returns rfl rfl (computes n)

theorem testPrice_C (n : Nat) : (testPrice n).C = 2 := by
  simp only [testPrice, Pair.add_C, compareQuote_cons]; rfl

theorem bodyPrice_posC (n : Nat) : 0 < (price n).C := by
  match n with
  | 0 => simp only [price, Pair.add_C, testPrice_C]; omega
  | 1 => simp only [price, Pair.add_C, testPrice_C]; omega
  | n+2 => simp only [price, Pair.add_C, testPrice_C]; omega

theorem fullPrice_posW (n : Nat) : 0 < (fullPrice n).W := price_work_pos (correct n).1

theorem fullPrice_posC (n : Nat) : 0 < (fullPrice n).C := by
  have h := bodyPrice_posC n
  simp only [fullPrice, Pair.add_C]; omega

/-- The whole behaviour on a natural n: see `Returns` in General.lean. New; the two frozen statements on a
short allowance follow from it. -/
theorem whole (n : Nat) : Returns program (.nat n) (.nat (n % 2)) (fullPrice n) := returns_of_price (correct n)

theorem workShort (n : Nat) (o : Outcome) :
    Runs program none (.nat n) ⟨(fullPrice n).W-1,(fullPrice n).C⟩ o →
      o.result.isCut = true := by
  intro h
  obtain ⟨r, hr, _⟩ := (whole n).one_work_less h
  rw [hr]; rfl

theorem constructionShort (n : Nat) (o : Outcome) :
    Runs program none (.nat n) ⟨(fullPrice n).W,(fullPrice n).C-1⟩ o →
      o.result.isCut = true := by
  intro h
  obtain ⟨r, hr, _⟩ := (whole n).one_construction_less (fullPrice_posC n) h
  rw [hr]; rfl

/-! ## Stronger statements

`whole` says of every allowance what the frozen five say of some. The rest makes the price a formula that can
be read, and says what happens on an input that is no natural. -/

/-- Every check before entry passes for every natural, not only the one on the text of the program. -/
theorem enters (n : Nat) : program.enters none (.nat n) = true := by
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩

/-- On an input that is no natural the program returns none, at the price (6,0). -/
theorem not_a_number {x : Value} (hx : ∀ n, x ≠ .nat n) : Returns program x .none ⟨6, 0⟩ := by
  have h : Computes program [x] body .none ⟨5, 0⟩ := by
    have h₁ := computes_prim (P := program) (env := [x]) (s := at_ "cmp") (op := .compare)
      (l := .loc (at_ "n1") 0) (r := .lit (at_ "one") (.nat 1)) (computes_loc rfl) computes_lit
    have h₂ := computes_caseOf_outside (s := at_ "test") (c := order)
      (arms := [(0,.lit (at_ "zero") (.nat 0)),(1,.lit (at_ "oneBase") (.nat 1))]) (els := some branch) h₁
      (by cases x with
        | nat n => exact absurd rfl (hx n)
        | _ => rfl)
    cases x with
    | nat n => exact absurd rfl (hx n)
    | _ => exact h₂
  exact program_returns_whole rfl rfl h

/-- Work of the visit that takes j pairs down to j − 1, by the digits a of the number it starts from. -/
def visitWork (j : Nat) : Nat :=
  let a := bits j + 1
  5 * a + 14 + 4 * (bits (2 * a + 6) + bits (2 * a + 8))

/-- Construction of the same visit: 2 for the comparison and the digits of what is left. -/
def visitCons (j : Nat) : Nat := 2 + if j = 1 then 1 else bits (j - 1) + 1

theorem visit_price {j r : Nat} (hj : 1 ≤ j) (hr : r < 2) :
    testPrice (2 * j + r) + stepPrice (2 * j + r) = ⟨visitWork j, visitCons j⟩ := by
  have hb := bits_double hj hr
  have hp := bits_pos j
  have h1 : bits 1 = 1 := rfl
  have h2 : bits 2 = 2 := rfl
  apply Pair.ext'
  · have hw : (compareQuote (2 * j + r) 1).price.W = bits j + 1 + 1 + 3 + 4 * pw (bits j + 1) 1 + 1 := by
      simp only [compareQuote, hb, h1]; rw [ite_eq_right (by omega)]; rfl
    simp only [testPrice, stepPrice, Pair.add_W, hw]
    simp only [subQuote, Quote.price, hb, h2, pw, visitWork, localQuote, literalQuote, callQuote, Quote.known]
    rw [show max (bits j + 1) 2 = bits j + 1 by omega,
      show 2 * (bits j + 1 + 1 + 2) = 2 * (bits j + 1) + 6 by omega,
      show 2 * (bits j + 1 + 2 + 2) = 2 * (bits j + 1) + 8 by omega]
    omega
  · simp only [Pair.add_C, testPrice_C, stepPrice, subQuote, Quote.price, visitCons, localQuote, literalQuote,
      callQuote, Quote.known]
    by_cases h : j = 1
    · subst h
      rw [ite_eq_left rfl]
      have : 2 * 1 + r - 2 = r := by omega
      rw [this]
      have : bits r = 1 := by rcases (show r = 0 ∨ r = 1 by omega) with rfl | rfl <;> rfl
      omega
    · rw [ite_eq_right h, show 2 * j + r - 2 = 2 * (j - 1) + r by omega, bits_double (by omega) hr]
      omega

/-- The exact price without a recursion through the program: it depends on n only through m = n / 2, the
number of calls. -/
theorem fullPrice_sum (n : Nat) :
    fullPrice n = ⟨28 + sumFrom1 visitWork (n / 2), 2 + sumFrom1 visitCons (n / 2)⟩ := by
  match n with
  | 0 => rfl
  | 1 => rfl
  | n+2 =>
    have ih := fullPrice_sum n
    have hv := visit_price (j := n / 2 + 1) (r := n % 2) (by omega) (by omega)
    rw [show 2 * (n / 2 + 1) + n % 2 = n + 2 by omega] at hv
    have hw := congrArg Pair.W ih
    have hc := congrArg Pair.C ih
    have vw := congrArg Pair.W hv
    have vc := congrArg Pair.C hv
    rw [show (n + 2) / 2 = n / 2 + 1 by omega]
    simp only [fullPrice, price, sumFrom1, Pair.add_W, Pair.add_C] at *
    exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
termination_by n

theorem sum_visitCons (m : Nat) (hm : 1 ≤ m) :
    sumFrom1 visitCons m + 2 ^ bits m = 3 * m + 1 + m * bits m := by
  have key : ∀ m, sumFrom1 visitCons (m + 1) = 3 * (m + 1) + sumFrom1 bits m := by
    intro m
    induction m with
    | zero => rfl
    | succ m ih =>
      rw [sumFrom1, ih]
      simp only [sumFrom1, visitCons]
      rw [ite_eq_right (by omega), show m + 1 + 1 - 1 = m + 1 by omega]; omega
  obtain ⟨m, rfl⟩ : ∃ l, m = l + 1 := ⟨m - 1, by omega⟩
  have h := sum_bits (m + 1) hm
  rw [key]
  simp only [sumFrom1] at h
  rw [Nat.succ_mul] at h
  omega

/-- The construction in closed form: with m = n / 2 ≥ 1 and L the number of binary digits of m it is
m·L + 3m + 3 − 2^L. (For n = 0 and n = 1 it is 2.) -/
theorem construction_closed (n : Nat) (hn : 2 ≤ n) :
    (fullPrice n).C + 2 ^ bits (n / 2) = n / 2 * bits (n / 2) + 3 * (n / 2) + 3 := by
  have h := sum_visitCons (n / 2) (by omega)
  rw [fullPrice_sum]; simp only; omega

/-- A bound for the work: at most 28 + m·(5L + 19 + 4·(bits(2L+8) + bits(2L+10))), L the digits of m = n / 2. -/
theorem work_bound (n : Nat) :
    (fullPrice n).W ≤ 28 + n / 2 * (5 * bits (n / 2) + 19 +
      4 * (bits (2 * bits (n / 2) + 8) + bits (2 * bits (n / 2) + 10))) := by
  rw [fullPrice_sum]
  apply Nat.add_le_add_left
  apply sumFrom1_le
  intro j _ hj
  have h := bits_mono hj
  have h₁ := bits_mono (show 2 * (bits j + 1) + 6 ≤ 2 * bits (n / 2) + 8 by omega)
  have h₂ := bits_mono (show 2 * (bits j + 1) + 8 ≤ 2 * bits (n / 2) + 10 by omega)
  simp only [visitWork]; omega

/-- The values of the author's table, computed by the kernel from `fullPrice_sum`. -/
theorem table : [0, 1, 2, 127, 128, 199, 255, 256, 257, 511, 512, 513].map fullPrice =
    [⟨28,2⟩, ⟨28,2⟩, ⟨84,5⟩, ⟨5310,506⟩, ⟨5404,515⟩, ⟨8694,865⟩, ⟨11326,1145⟩, ⟨11425,1155⟩, ⟨11425,1155⟩,
     ⟨23998,2552⟩, ⟨24102,2563⟩, ⟨24102,2563⟩] := by
  simp only [List.map, fullPrice_sum]; decide +kernel

end LoomE3.Parity
