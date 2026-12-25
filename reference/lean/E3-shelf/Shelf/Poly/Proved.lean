import Shelf.Poly.Certificates
/-
Program 12 of the shelf: a yes of either kind means that the polynomial of the question is irreducible over the rational numbers.
The statement is `irreducibleRun`; the definitions that it speaks of come first. The examples at the end show for each a case where it
holds and one where it doesn't.
-/
namespace LoomE3.ShelfPoly
open Poly12 Poly12.Generated
set_option maxRecDepth 100000

/-! ## What the theorem speaks of

A list of rational numbers is a polynomial, written from the constant upwards. Two lists that differ by zeros at the end are the same
polynomial, so everything here speaks of coefficients and not of lengths. -/

/-- The coefficient of x^i; 0 beyond the end of the list. -/
def coeff (f : List Rat) (i : Nat) : Rat := f[i]?.getD 0

/-- The coefficient of x^i in g·h: the sum of g_j·h_(i-j) over j = 0, …, n - 1; the product takes n = i + 1. -/
def productTo (g h : List Rat) (i : Nat) : Nat → Rat
  | 0 => 0
  | j + 1 => productTo g h i j + coeff g j * coeff h (i - j)

/-- f = g·h, as polynomials. -/
def IsProduct (f g h : List Rat) : Prop := ∀ i, coeff f i = productTo g h i (i + 1)

/-- A constant, 0 included: no power of x has a coefficient other than 0. -/
def Constant (f : List Rat) : Prop := ∀ i, 0 < i → coeff f i = 0

/-- **Irreducible over the rational numbers**: not a constant, and in every product f = g·h one of the two factors is a constant.
(Then this constant isn't 0, since f isn't.) Nothing is asked of leading coefficients, neither of f nor of g and h. -/
def Irreducible (f : List Rat) : Prop := ¬ Constant f ∧ ∀ g h, IsProduct f g h → Constant g ∨ Constant h

/-! ## From rational factors to whole ones -/

theorem coeff_nil (i : Nat) : coeff [] i = 0 := by simp [coeff]
theorem coeff_zero (a : Rat) (f) : coeff (a :: f) 0 = a := by simp [coeff]
theorem coeff_succ (a : Rat) (f) (i : Nat) : coeff (a :: f) (i + 1) = coeff f i := by simp [coeff]

theorem coeff_whole (as : List Int) (i : Nat) : coeff (as.map fun a : Int => (a : Rat)) i = (MathGauss.coeff as i : Rat) := by
  induction as generalizing i with
  | nil => exact coeff_nil i
  | cons a as ih => cases i with
    | zero => exact coeff_zero ..
    | succ i => rw [List.map_cons, coeff_succ, ih]; rfl

/-- The same sum, from the other end: how the proofs in `MathInt.lean` write a product. -/
theorem product_cons (a : Rat) (g h : List Rat) (i n : Nat) :
    productTo (a :: g) h i (n + 1) = a * coeff h i + productTo g h (i - 1) n := by
  induction n with
  | zero => simp [productTo, coeff_zero, Rat.add_comm]
  | succ n ih => rw [productTo, ih, productTo, coeff_succ, show i - (n + 1) = i - 1 - n by omega, Rat.add_assoc]

theorem product_whole (a b : List Int) (g h : List Rat) (d e : Rat) (ha : ∀ i, (MathGauss.coeff a i : Rat) = d * coeff g i)
    (hb : ∀ i, (MathGauss.coeff b i : Rat) = e * coeff h i) (i : Nat) : (MathGauss.conv a b i : Rat) = d * e * productTo g h i (i + 1) := by
  induction a generalizing g i with
  | nil =>
    have hz : ∀ j, d * coeff g j = 0 := fun j => by rw [← ha]; rfl
    have : ∀ n, d * productTo g h i n = 0 := by
      intro n
      induction n with
      | zero => exact Rat.mul_zero _
      | succ n ih => rw [productTo, Rat.mul_add, ih, ← Rat.mul_assoc, hz, Rat.zero_mul, Rat.add_zero]
    rw [Rat.mul_comm d e, Rat.mul_assoc, this, Rat.mul_zero]; rfl
  | cons x a ih =>
    have hs : ∀ g' : List Rat, (∀ j, coeff g' j = coeff g (j + 1)) → ∀ j, (MathGauss.coeff a j : Rat) = d * coeff g' j :=
      fun g' hg j => by rw [hg, ← ha]; rfl
    have hx : (x : Rat) = d * coeff g 0 := ha 0
    obtain ⟨y, g', hy, hg⟩ : ∃ y g', y = coeff g 0 ∧ ∀ j, coeff g' j = coeff g (j + 1) := ⟨_, g.drop 1, rfl, fun j => by simp [coeff]⟩
    have same : ∀ n, productTo g h i n = productTo (y :: g') h i n := by
      intro n
      induction n with
      | zero => rfl
      | succ n ihn => rw [productTo, productTo, ihn]; cases n with
        | zero => rw [coeff_zero, hy]
        | succ n => rw [coeff_succ, hg]
    rw [same, product_cons, hy]
    cases i with
    | zero =>
      show ((x * MathGauss.coeff b 0 : Int) : Rat) = _
      rw [Rat.intCast_mul, hx, hb, productTo, Rat.add_zero]; grind
    | succ i =>
      show ((x * MathGauss.coeff b (i + 1) + MathGauss.conv a b i : Int) : Rat) = _
      rw [Rat.intCast_add, Rat.intCast_mul, hx, hb, ih g' (hs g' hg)]; simp only [Nat.add_sub_cancel]; grind

/-- One denominator for all coefficients. -/
theorem denominator (g : List Rat) : ∃ (d : Nat) (a : List Int), 0 < d ∧ ∀ i, (MathGauss.coeff a i : Rat) = (d : Rat) * coeff g i := by
  induction g with
  | nil => exact ⟨1, [], by omega, fun i => by rw [coeff_nil, Rat.mul_zero]; rfl⟩
  | cons x g ih =>
    obtain ⟨d, a, hd, h⟩ := ih
    refine ⟨x.den * d, (x.num * d) :: a.map (x.den * ·), Nat.mul_pos x.den_pos hd, fun i => ?_⟩
    have hx : (x.den : Rat) * x = x.num := by
      have h := Rat.divInt_eq_div x.num x.den
      rw [Rat.num_divInt_den] at h
      have h0 : (x.den : Rat) ≠ 0 := fun h => x.den_nz (Rat.natCast_eq_zero_iff.1 h)
      rw [Rat.mul_comm]; exact (congrArg (· * (x.den : Rat)) h).trans (Rat.div_mul_cancel h0)
    cases i with
    | zero => rw [coeff_zero]; show ((x.num * d : Int) : Rat) = _; rw [Rat.intCast_mul, ← hx, Rat.natCast_mul, Rat.intCast_natCast]; grind
    | succ i =>
      rw [coeff_succ]; show (MathGauss.coeff (a.map (x.den * ·)) i : Rat) = _
      rw [MathGauss.coeff_map _ (Int.mul_zero _), Rat.intCast_mul, h, Rat.natCast_mul, Rat.intCast_natCast]; grind

/-- A list of whole numbers that isn't a constant has a degree, and it is positive. -/
theorem degree (a : List Int) (h : ∃ i, 0 < i ∧ MathGauss.coeff a i ≠ 0) : ∃ m, 0 < m ∧ MathGauss.Degree a m := by
  have key : ∀ n, (∀ i, n ≤ i → MathGauss.coeff a i = 0) → ∃ m, 0 < m ∧ MathGauss.Degree a m := by
    intro n
    induction n with
    | zero => intro hn; obtain ⟨i, _, hi⟩ := h; exact absurd (hn i (Nat.zero_le i)) hi
    | succ n ih =>
      intro hn
      by_cases h0 : MathGauss.coeff a n = 0
      · exact ih fun i hi => if e : i = n then e ▸ h0 else hn i (by omega)
      · refine ⟨n, ?_, h0, fun i hi => hn i hi⟩
        obtain ⟨i, hi, hne⟩ := h
        rcases Nat.eq_zero_or_pos n with rfl | hp
        · exact absurd (hn i hi) hne
        · exact hp
  exact key a.length (MathGauss.coeff_length_zero a)

theorem irreducible_of_whole {as : List Int} (hl : 2 ≤ as.length) (h1 : as.getLastD 0 = 1) (h : MathGauss.IrreducibleQ as) :
    Irreducible (as.map fun a : Int => (a : Rat)) := by
  refine ⟨fun hc => ?_, fun g k hp => ?_⟩
  · have hd := MathGauss.monic_degree as h1
    have := hc (as.length - 1) (by omega)
    rw [coeff_whole] at this
    exact absurd (hd.2.symm.trans (Rat.intCast_inj.1 this)) (by decide)
  · refine Classical.byContradiction fun hn => h ?_
    obtain ⟨hg, hk⟩ := not_or.1 hn
    obtain ⟨d, a, hd, ha⟩ := denominator g
    obtain ⟨e, b, he, hb⟩ := denominator k
    have pos : ∀ {n : Nat}, 0 < n → (n : Rat) ≠ 0 := fun hn h0 => by have := Rat.natCast_inj.1 (h0.trans (show (0 : Rat) = ((0 : Nat) : Rat) from rfl)); omega
    have up : ∀ {g : List Rat} {d : Nat} {a : List Int}, 0 < d → (∀ i, (MathGauss.coeff a i : Rat) = d * coeff g i) → ¬ Constant g →
        ∃ i, 0 < i ∧ MathGauss.coeff a i ≠ 0 := by
      intro g d a hd ha hg
      refine Classical.byContradiction fun hno => hg fun i hi => ?_
      have h0 : MathGauss.coeff a i = 0 := Classical.byContradiction fun h0 => hno ⟨i, hi, h0⟩
      have := ha i; rw [h0] at this
      exact (Rat.mul_eq_zero.1 this.symm).resolve_left (pos hd)
    obtain ⟨m, hm, hma⟩ := degree a (up hd ha hg)
    obtain ⟨n, hn, hnb⟩ := degree b (up he hb hk)
    refine ⟨a, b, m, n, d, e, hm, hn, hd, he, hma, hnb, fun i => Rat.intCast_inj.1 ?_⟩
    rw [product_whole a b g k d e ha hb i, ← hp i, coeff_whole, Rat.intCast_mul, Rat.intCast_mul]; rfl

/-! ## The program -/

/-- The answers that say: irreducible. Kind 1 is Eisenstein's test, kind 2 the factors modulo primes. -/
def yes (kind : Nat) : Value := .case ⟨"answer", 3⟩ kind (.tuple [])
/-- The input of the program: the whole coefficients from the constant upwards, as nested pairs that end in ⟨⟩, and a certificate c.
A number i is `zrow.0(i)`, and `zrow.1(-i - 1)` if it is negative. -/
def question (as : List Int) (c : Value) : Value := .tuple [IntList.pl as, c]

/-- **A yes of either kind means irreducible over the rational numbers**, for every input, schedule and allowance. -/
theorem irreducibleRun (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs program σ x k o)
    (hy : o.result = .returned (yes 1) ∨ o.result = .returned (yes 2)) :
    ∃ as c, x = question as c ∧ as.getLastD 0 = 1 ∧ Irreducible (as.map fun a : Int => (a : Rat)) := by
  obtain ⟨j, hj, hr⟩ : ∃ j, (j = 1 ∨ j = 2) ∧ o.result = .returned (IntList.ans j) := by
    rcases hy with hy | hy
    · exact ⟨1, .inl rfl, hy⟩
    · exact ⟨2, .inr rfl, hy⟩
  obtain ⟨as, c, hx, hl, h1, hi, _⟩ := ordinaryEitherYes h hr hj
  exact ⟨as, c, hx, h1, irreducible_of_whole hl h1 hi⟩

/-- Exactly the right certificates get the yes, from some allowance. -/
theorem yes_iff_good (x : Value) :
    ((∃ σ k o, Runs program σ x k o ∧ o.result = .returned (yes 1)) ↔ ∃ as p s, x = IntList.eisenInput as p s ∧ IntList.EisenCertGood as p s) ∧
    ((∃ σ k o, Runs program σ x k o ∧ o.result = .returned (yes 2)) ↔ ∃ as rs, x = modInput as rs ∧ ModCertGood as rs) := by
  constructor
  · rw [← value_iff_run]; exact IntList.entryEisenIff x
  · rw [← value_iff_run]
    exact ⟨mod_entry_extract, fun ⟨as, rs, hx, h⟩ => hx ▸ mod_entry_good as rs h⟩

/-- With a right certificate the program returns the yes, at some price: every allowance that covers it is enough. -/
theorem accepts : (∀ {as p s}, IntList.EisenCertGood as p s → ∃ q, Returns program (IntList.eisenInput as p s) (yes 1) q) ∧
    ∀ {as rs}, ModCertGood as rs → ∃ q, Returns program (modInput as rs) (yes 2) q :=
  ⟨fun h => returns_of_value (IntList.mainEisenGood _ _ _ h), fun h => returns_of_value (mod_entry_good _ _ h)⟩

theorem admitted12 : program.admitted = true := by decide +kernel
theorem screened12 : program.screened = true := by decide +kernel
/-- The edition lets the program in with every input whose cases are those of the program. -/
theorem enters_poly (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, admitted12, screened12, Program.scheduleOk]

/-! ## Each definition once true, once false -/

/-- Zeros at the end and a common factor make no difference. -/
theorem Irreducible.scaled {f f' : List Rat} (h : Irreducible f) (c : Rat) (hc : c ≠ 0) (he : ∀ i, coeff f' i = c * coeff f i) : Irreducible f' := by
  have cancel : c⁻¹ * c = 1 := Rat.inv_mul_cancel c hc
  refine ⟨fun hn => h.1 fun i hi => ?_, fun g k hp => ?_⟩
  · exact (Rat.mul_eq_zero.1 ((he i).symm.trans (hn i hi))).resolve_left hc
  · have hm : ∀ i, coeff (g.map (c⁻¹ * ·)) i = c⁻¹ * coeff g i := fun i => by
      simp only [coeff, List.getElem?_map]; cases g[i]? <;> simp [Rat.mul_zero]
    have hq : ∀ i n, productTo (g.map (c⁻¹ * ·)) k i n = c⁻¹ * productTo g k i n := by
      intro i n
      induction n with
      | zero => exact (Rat.mul_zero _).symm
      | succ n ih => rw [productTo, productTo, ih, hm, Rat.mul_add, Rat.mul_assoc]
    refine (h.2 (g.map (c⁻¹ * ·)) k fun i => ?_).imp_left fun hg i hi => ?_
    · rw [hq, ← hp i, he, ← Rat.mul_assoc, cancel, Rat.one_mul]
    · have := hg i hi
      rw [hm] at this
      exact (Rat.mul_eq_zero.1 this).resolve_left fun h0 => by rw [h0, Rat.zero_mul] at cancel; exact absurd cancel (by decide)

/-- An input holds one polynomial only. -/
theorem pl_inj {as bs : List Int} (h : IntList.pl as = IntList.pl bs) : as = bs := by
  induction as generalizing bs with
  | nil => cases bs with
    | nil => rfl
    | cons b bs => simp [IntList.pl, vl, Value.empty] at h
  | cons a as ih => cases bs with
    | nil => simp [IntList.pl, vl, Value.empty] at h
    | cons b bs =>
      simp only [IntList.pl, vl, List.map_cons, Value.tuple.injEq, List.cons.injEq, and_true] at h
      have hab : a = b := by cases a <;> cases b <;> simp_all [IntList.z]
      rw [hab, ih h.2]

/-- The two certificates of the shelf, for x² + 2 and x⁴ + 3x³ - 7x² + 1. -/
theorem good1 : IntList.EisenCertGood [2, 0, 1] 2 0 := by
  refine ⟨by decide, rfl, by decide, by decide, fun i hi => ?_, by decide⟩
  have : i = 0 ∨ i = 1 := by simp at hi; omega
  rcases this with rfl | rfl <;> decide
def rows2 : List (Nat × List (List Nat)) := [(2, [[1, 1], [1, 1, 0, 1]]), (3, [[1, 0, 1], [1, 0, 1]])]

/-- Is this the end of a run with the yes of this kind and this price? A long run is decided faster so than by unfolding. -/
def isYes (kind : Nat) (p : Pair) : Option (End × Pair) → Bool
  | some (.returned (.case ⟨"answer", 3⟩ i (.tuple [])), q) => decide (i = kind ∧ q = p)
  | _ => false
theorem of_isYes {kind p r} (h : isYes kind p r = true) : r = some (.returned (yes kind), p) := by
  unfold isYes at h; split at h
  · obtain ⟨rfl, rfl⟩ := of_decide_eq_true h; rfl
  · contradiction

/-- The two inputs of the shelf, computed step by step by the kernel, with the shelf's answers and prices. -/
theorem returns1 : Returns program (IntList.eisenInput [2, 0, 1] 2 0) (yes 1) ⟨2897, 234⟩ :=
  returns_of_computed (n := 3000) (k := ⟨10000, 1000⟩) (by exact rfl)
theorem returns2 : Returns program (modInput [1, 0, -7, 3, 1] rows2) (yes 2) ⟨54074, 4657⟩ :=
  returns_of_computed (n := 60000) (k := ⟨100000, 10000⟩) (of_isYes (by decide +kernel))

theorem irreducible1 : Irreducible [2, 0, 1] := irreducible_of_whole (as := [2, 0, 1]) (by decide) rfl (IntList.certIrreducible good1)
theorem irreducible2 : Irreducible [1, 0, -7, 3, 1] := by
  obtain ⟨o, h, _, hr, _⟩ := returns2 ⟨54074, 4657⟩
  obtain ⟨as, c, hx, _, hi⟩ := irreducibleRun none _ _ o h (.inr (hr ⟨Nat.le_refl _, Nat.le_refl _⟩).1)
  have : as = [1, 0, -7, 3, 1] := (pl_inj (by simp only [modInput, question, Value.tuple.injEq, List.cons.injEq] at hx; exact hx.1)).symm
  subst this; exact hi
/-- 3x² + 6, also written with a zero more. -/
example : Irreducible [6, 0, 3] ∧ Irreducible [6, 0, 3, 0] :=
  ⟨irreducible1.scaled 3 (by decide) (by simp only [coeff]; intro i; match i with | 0 | 1 | 2 | n + 3 => simp <;> decide +kernel),
   irreducible1.scaled 3 (by decide) (by simp only [coeff]; intro i; match i with | 0 | 1 | 2 | 3 | n + 4 => simp <;> decide +kernel)⟩
/-- Constants aren't irreducible, and 0 isn't. -/
example : ¬ Irreducible [] ∧ ¬ Irreducible [5] ∧ ¬ Irreducible [5, 0] := by
  refine ⟨fun h => h.1 ?_, fun h => h.1 ?_, fun h => h.1 ?_⟩ <;> intro i hi <;> match i with | 1 | n + 2 => simp [coeff]
/-- x² - 1 = (x - 1)(x + 1) = (x/2 - 1/2)(2x + 2). -/
example : ¬ Irreducible [-1, 0, 1] := fun h => by
  have beyond : ∀ i n, 3 ≤ i → productTo [-1/2, 1/2] [2, 2] i n = 0 := by
    intro i n hi
    induction n with
    | zero => rfl
    | succ n ih =>
      rw [productTo, ih, Rat.zero_add]
      by_cases hn : n < 2
      · rw [show coeff [2, 2] (i - n) = 0 by simp [coeff, show 2 ≤ i - n by omega], Rat.mul_zero]
      · rw [show coeff [-1/2, 1/2] n = 0 by simp [coeff, show 2 ≤ n by omega], Rat.zero_mul]
  have product : IsProduct [-1, 0, 1] [-1/2, 1/2] [2, 2] := fun i => by
    match i with
    | 0 | 1 | 2 => decide +kernel
    | n + 3 => exact (beyond _ _ (by omega)).symm
  rcases h.2 _ _ product with h | h <;> exact absurd (h 1 (by decide)) (by decide +kernel)

end LoomE3.ShelfPoly
