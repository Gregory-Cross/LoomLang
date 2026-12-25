import Shelf.Poly.Proved
/-
Program 12 of the shelf, the third kind of evidence: `answer.0(⟨⟩)` means that the polynomial is a product of two polynomials that aren't constants.
The statement is `productRun`; `product_iff` says which evidence gets this answer, and `product_exists` that every polynomial that can be split has some.
-/
namespace LoomE3.ShelfPoly
open Poly12 Poly12.Generated Poly12.IntList
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

/-! ## What the program does with a product -/

theorem f_eq_value (vs : List Value) : program.value 20 vs = ev program.value vs body_f_eq := value_plain (d := definition_f_eq) rfl rfl

theorem listEq (as bs : List Int) : program.value 20 [pl as, pl bs] = some (.nat (if as = bs then 1 else 0)) := by
  induction as generalizing bs with
  | nil =>
    cases bs <;> rw [f_eq_value, body_f_eq] <;> read <;>
      simp [pl, vl, Value.empty, lengthEvent, qNE00, qNE20, cmp_nat]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_eq_value, body_f_eq]; read
      simp [pl, vl, Value.empty, lengthEvent, qNE00, qNE20, cmp_nat]
    | cons b bs =>
      have hq := zEq cmpLaw a b
      rw [f_eq_value, body_f_eq]; read
      simp only [pl_cons, lengthEvent, List.length_cons, List.length_nil, Nat.reduceAdd, qNE20, cmp_nat, getEvent, List.getElem?_cons_zero,
        List.getElem?_cons_succ, Option.getD_some, Option.bind_some, Option.bind_assoc, ih, Nat.reduceLT, ite_true, ite_false]
      rw [← Option.bind_assoc, hq]
      by_cases h : a = b <;> simp [h, cmp_nat]

/-- The evidence: the two factors, written like the polynomial. -/
def factors (bs cs : List Int) : Value := .case ⟨"claim", 3⟩ 0 (.tuple [pl bs, pl cs])

theorem claim0_extract (as : List Int) (cert : Value) (h : program.value 49 [pl as, cert] = some (ans 0)) :
    ∃ g k, cert = .case ⟨"claim", 3⟩ 0 (.tuple [g, k]) ∧ Accepted 15 [g] ∧ Accepted 15 [k] ∧
      ((program.value 19 [g, k]).bind fun v => program.value 20 [pl as, v]) = some (.nat 1) := by
  rw [f_claim_value, body_f_claim] at h
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_cas, ev_len, ev_get, ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some,
    List.getElem?_cons_zero, List.getElem?_cons_succ] at h
  cases cert with
  | nat n => simp [onCase, Value.none, ans, option] at h
  | tuple vs => simp [onCase, Value.none, ans, option] at h
  | case c j v =>
    by_cases hc : c = ⟨"claim", 3⟩
    · subst c
      simp only [onCase, ite_true] at h
      have hn : ans 0 ≠ Value.nat 0 := by simp [ans]
      have hno : ans 0 ≠ Value.none := by simp [ans, Value.none, option]
      by_cases h0 : 0 = j
      · subst j
        simp only [ite_true] at h
        obtain ⟨hl, h⟩ := cmpGateResult hn hno h
        cases v with
        | nat n => simp [lengthEvent, qNatEq_all, Value.none] at hl
        | case c j w => simp [lengthEvent, qNatEq_all, Value.none] at hl
        | tuple vs =>
          have hl : vs.length = 2 := by
            simp only [lengthEvent, qNatEq, Option.some.injEq, Value.nat.injEq] at hl
            exact Classical.byContradiction fun hx => by simp [hx] at hl
          obtain ⟨g, k, rfl⟩ : ∃ g k, vs = [g, k] := by
            match vs, hl with | [g, k], _ => exact ⟨g, k, rfl⟩
          have h := (cmpGateResult hn hno h).1
          simp only [bridge, Option.bind_some, getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some] at h
          have h : ((program.value 15 [g]).bind fun w => cmp w (.nat 1) (some (.nat 0)) ((program.value 15 [k]).bind fun w => cmp w (.nat 1) (some (.nat 0))
              (((program.value 19 [g, k]).bind fun v => program.value 20 [pl as, v]).bind fun w => cmp w (.nat 1) (some (.nat 0)) (some (.nat 1)) (some (.nat 0)))
              (some (.nat 0))) (some (.nat 0))) = some (.nat 1) := by
            simpa only [Option.bind_assoc, Option.bind_some, bridge, Option.bind_fun_some] using h
          obtain ⟨hg, h⟩ := cmpGate h
          obtain ⟨hk, h⟩ := cmpGate h
          exact ⟨g, k, rfl, hg, hk, cmpYes h⟩
      · simp only [h0, ite_false] at h
        by_cases h1 : 1 = j
        · subst j
          simp only [ite_true] at h
          have h' := (cmpGateResult hn hno (cmpGateResult hn hno h).2).2
          simp [ans] at h'
        · simp only [h1, ite_false] at h
          by_cases h2 : 2 = j
          · subst j
            simp only [ite_true] at h
            have h' := (cmpGateResult hn hno h).2
            simp [ans] at h'
          · simp [h2] at h
    · simp [onCase, hc, Value.none, ans, option] at h

/-- Which evidence is right: f = g·h, and each of g and h has at least two coefficients, the last one 1. -/
def ProductGood (as bs cs : List Int) : Prop :=
  2 ≤ as.length ∧ as.getLastD 0 = 1 ∧ 2 ≤ bs.length ∧ bs.getLastD 0 = 1 ∧ 2 ≤ cs.length ∧ cs.getLastD 0 = 1 ∧ as = mulP bs cs

theorem product_extract {x : Value} (h : program.value 11 [x] = some (ans 0)) :
    ∃ as bs cs, x = question as (factors bs cs) ∧ ProductGood as bs cs := by
  obtain ⟨as, cert, hx, hl, h1, hc⟩ := main_monic h
  obtain ⟨g, k, rfl, hg, hk, he⟩ := claim0_extract as cert hc
  obtain ⟨bs, rfl, hb, hb1⟩ := monic_extract hg
  obtain ⟨cs, rfl, hc, hc1⟩ := monic_extract hk
  rw [actualMul, Option.bind_some, listEq] at he
  refine ⟨as, bs, cs, hx, hl, h1, hb, hb1, hc, hc1, Classical.byContradiction fun hn => ?_⟩
  simp [hn] at he

theorem product_good (as bs cs : List Int) (h : ProductGood as bs cs) : program.value 11 [question as (factors bs cs)] = some (ans 0) := by
  obtain ⟨hl, h1, hb, hb1, hc, hc1, he⟩ := h
  have ma := monicTyped as; rw [ite_eq_left ⟨hl, h1⟩] at ma
  have mb := monicTyped bs; rw [ite_eq_left ⟨hb, hb1⟩] at mb
  have mc := monicTyped cs; rw [ite_eq_left ⟨hc, hc1⟩] at mc
  have eq := listEq as (mulP bs cs); rw [ite_eq_left he] at eq
  have hc : program.value 49 [pl as, factors bs cs] = some (ans 0) := by
    rw [f_claim_value, body_f_claim]
    simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get, ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some,
      List.getElem?_cons_zero, List.getElem?_cons_succ]
    simp [factors, onCase, evArms, lengthEvent, qNatEq, cmp_nat, getEvent, mb, mc, actualMul, eq, bridge, ans]
    rfl
  rw [main_value, body_main]; read
  simp [question, lengthEvent, qNatEq, cmp_nat, getEvent, ma, hc]

/-! ## In the words of fractions -/

/-- Whole numbers as fractions. -/
def fractions (as : List Int) : List Rat := as.map fun a : Int => (a : Rat)

theorem coeff_same (l : List Int) (i : Nat) : coeffZ l i = MathGauss.coeff l i := by
  induction l generalizing i with
  | nil => rfl
  | cons x l ih => cases i with
    | zero => rfl
    | succ i => exact ih i

theorem conv_same (a b : List Int) (i : Nat) : convZ a b i = MathGauss.conv a b i := by
  induction a generalizing i with
  | nil => rfl
  | cons x a ih => cases i <;> simp [convZ, MathGauss.conv, coeff_same, ih]

theorem isProduct_of_mul (bs cs : List Int) : IsProduct (fractions (mulP bs cs)) (fractions bs) (fractions cs) := by
  intro i
  have h := product_whole bs cs (fractions bs) (fractions cs) 1 1 (fun i => by rw [Rat.one_mul]; exact (coeff_whole bs i).symm)
    (fun i => by rw [Rat.one_mul]; exact (coeff_whole cs i).symm) i
  rw [Rat.mul_one, Rat.one_mul] at h
  rw [← h, ← conv_same, ← coeff_mulP, coeff_same]
  exact coeff_whole _ i

/-- A list that ends in 1 and has at least two coefficients isn't a constant. -/
theorem not_constant {bs : List Int} (hl : 2 ≤ bs.length) (h1 : bs.getLastD 0 = 1) : ¬ Constant (fractions bs) := fun hc => by
  have := hc (bs.length - 1) (by omega)
  rw [fractions, coeff_whole] at this
  exact absurd ((MathGauss.monic_degree bs h1).2.symm.trans (Rat.intCast_inj.1 this)) (by decide)

/-! ## The statements -/

/-- **`answer.0(⟨⟩)` means that f = g·h with g and h from the evidence, and neither is a constant**, for every input, schedule and allowance.
So f isn't irreducible. -/
theorem productRun (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs program σ x k o) (hy : o.result = .returned (yes 0)) :
    ∃ as bs cs, x = question as (factors bs cs) ∧ as.getLastD 0 = 1 ∧ IsProduct (fractions as) (fractions bs) (fractions cs) ∧
      ¬ Constant (fractions bs) ∧ ¬ Constant (fractions cs) ∧ ¬ Irreducible (fractions as) := by
  obtain ⟨as, bs, cs, hx, _, h1, hb, hb1, hc, hc1, he⟩ := product_extract (value_of_run h hy)
  have hp : IsProduct (fractions as) (fractions bs) (fractions cs) := he ▸ isProduct_of_mul bs cs
  have nb := not_constant hb hb1
  have nc := not_constant hc hc1
  exact ⟨as, bs, cs, hx, h1, hp, nb, nc, fun hi => (hi.2 _ _ hp).elim nb nc⟩

/-- Exactly the right evidence gets this answer, from some allowance. -/
theorem product_iff (x : Value) : (∃ σ k o, Runs program σ x k o ∧ o.result = .returned (yes 0)) ↔
    ∃ as bs cs, x = question as (factors bs cs) ∧ ProductGood as bs cs := by
  rw [← value_iff_run]
  exact ⟨product_extract, fun ⟨as, bs, cs, hx, h⟩ => hx ▸ product_good as bs cs h⟩

/-- **Every polynomial of the documented form that isn't irreducible has evidence that the program accepts** (Gauss's lemma). For the other two
kinds nothing like this holds: x⁴ - 10x² + 1 has no evidence of either kind (that isn't in Lean). -/
theorem product_exists (as : List Int) (hl : 2 ≤ as.length) (h1 : as.getLastD 0 = 1) (hn : ¬ Irreducible (fractions as)) :
    ∃ bs cs q, Returns program (question as (factors bs cs)) (yes 0) q := by
  have hr : MathGauss.RationalFactor as := Classical.byContradiction fun h => hn (irreducible_of_whole hl h1 h)
  obtain ⟨bs, cs, hb1, hb, hc1, hc, he, _⟩ := MathGauss.rational_transfer_core as h1 hl hr
  exact ⟨bs, cs, returns_of_value (product_good as bs cs ⟨hl, h1, hb, hb1, hc, hc1, he⟩)⟩

/-- x⁴ + 4 = (x² - 2x + 2)(x² + 2x + 2) has no root, and splits. -/
theorem sample_product : ProductGood [4, 0, 0, 0, 1] [2, -2, 1] [2, 2, 1] := by
  refine ⟨by decide, rfl, by decide, rfl, by decide, rfl, by decide⟩
/-- One is a right product, but a factor is a constant. -/
example : ¬ ProductGood [2, 0, 1] [1] [2, 0, 1] := fun h => absurd h.2.2.1 (by decide)

end LoomE3.ShelfPoly
