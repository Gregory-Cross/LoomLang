import Shelf.Poly.EisenLower
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 12000000
set_option linter.unusedSimpArgs false

def shifted (as : List Int) (s : Nat) := if s=0 then as else shiftP as

def eisOK (as : List Int) (p s : Nat) : Bool :=
  decide (p=2 ∨ p=3 ∨ p=5 ∨ p=7) && decide (s=0 ∨ s=1) &&
  lowerOK p (shifted as s) && (intRes ((shifted as s).headD 0) (p*p) != 0)

/-- No shape promise on the prime or shift is needed in the inversion. The polynomial
is the exact list produced by entry's separately proved arbitrary-value guard. -/
theorem eisenVal {as : List Int} (p s : Nat)
    (hne : shifted as s ≠ []) :
    program.value 25 [pl as,.nat p,.nat s] = some (.nat (if eisOK as p s then 1 else 0)) := by
  rw [f_eisen_value,body_f_eisen]; read
  simp only [primeVal,Option.bind_some,cmp_nat,bridge]
  by_cases hp : p=2 ∨ p=3 ∨ p=5 ∨ p=7
  · simp only [hp,ite_true,Nat.lt_irrefl,ite_false,Option.bind_some,bridge,cmp_nat]
    by_cases hs0:s=0
    · subst s
      simp [shifted] at hne
      obtain ⟨a,as',rfl⟩ := List.exists_cons_of_ne_nil hne
      have hpos : 0<p := by omega
      simp [shifted,eisOK,hp,cmp_nat,bridge,lowerVal p hpos a as',pl_cons,getEvent,nmulVal,remLaw a (p*p) (Nat.mul_pos hpos hpos)]
      have hl := lowerVal p hpos a as'
      simp only [pl_cons] at hl
      rw [hl]
      cases h : lowerOK p (a::as') <;> simp [h,cmp_nat,bridge]
      all_goals by_cases hr : intRes a (p*p)=0 <;> simp [hr,bridge,cmp_nat]
    · by_cases hs1:s=1
      · subst s
        have hpos:0<p := by omega
        have hn : shiftP as ≠ [] := by simpa [shifted] using hne
        obtain ⟨a,as',ha⟩ := List.exists_cons_of_ne_nil hn
        simp [eisOK,shifted,hp,cmp_nat,bridge,actualShift,ha,lowerVal p hpos a as',pl_cons,getEvent,nmulVal,remLaw a (p*p) (Nat.mul_pos hpos hpos)]
        have hl := lowerVal p hpos a as'
        simp only [pl_cons] at hl
        rw [hl]
        cases h : lowerOK p (a::as') <;> simp [h,cmp_nat,bridge]
        all_goals by_cases hr : intRes a (p*p)=0 <;> simp [hr,bridge,cmp_nat]
      · simp [eisOK,hp,hs0,hs1,cmp_nat,bridge]
  · simp [eisOK,hp,cmp_nat,bridge]

theorem primeWrong (p : Value) (h : ∀ n, p ≠ .nat n) :
    program.value 22 [p] = some Value.none := by
  rw [f_prime_value,body_f_prime];read
  cases p with
  | nat n => exact False.elim (h n rfl)
  | case c j w => simp [cmp,bridge,Value.none]
  | tuple vs => simp [cmp,bridge,Value.none]

theorem eisenArgs {f p s : Value} (h : program.value 25 [f,p,s]=some (.nat 1)) :
    ∃ pn sn, p=.nat pn ∧ s=.nat sn := by
  rw [f_eisen_value,body_f_eisen] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases p with
  | tuple vs => simp [primeWrong (.tuple vs) (by intro; simp),cmp,Value.none] at h
  | case c j w => simp [primeWrong (.case c j w) (by intro; simp),cmp,Value.none] at h
  | nat pn =>
    refine ⟨pn,?_⟩
    cases s with
    | nat sn => exact ⟨sn,rfl,rfl⟩
    | tuple vs =>
      by_cases hp : pn=2 ∨ pn=3 ∨ pn=5 ∨ pn=7 <;> simp [primeVal,hp,cmp_nat,cmp,bridge,Value.none] at h
    | case c j w =>
      by_cases hp : pn=2 ∨ pn=3 ∨ pn=5 ∨ pn=7 <;> simp [primeVal,hp,cmp_nat,cmp,bridge,Value.none] at h

#print axioms eisenVal
#print axioms eisenArgs
end LoomE3.Poly12.IntList
