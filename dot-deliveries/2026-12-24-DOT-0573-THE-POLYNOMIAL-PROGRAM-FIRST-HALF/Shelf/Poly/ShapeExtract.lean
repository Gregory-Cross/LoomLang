import Shelf.Poly.Shape
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 6000000

def emptyV : Value → Bool
  | .tuple [] => true
  | _ => false

theorem valid_pair (a t : Value) :
    program.value 12 [.tuple [a,t]] =
    if (decZ a).isSome then
      (program.value 12 [t]).bind fun w => cmp w (.nat 1) (some (.nat 0))
        (if emptyV t then (program.value 0 [a]).bind fun w =>
          cmp w (.nat 0) (some (.nat 1)) (some (.nat 0)) (some (.nat 1))
         else some (.nat 1)) (some (.nat 0))
    else some (.nat 0) := by
  rw [f_valid_value,body_f_valid];read
  simp [lengthEvent,getEvent,qNatEq,isIntVal,cmp_nat,bridge]
  cases h:decZ a <;> simp [h,cmp_nat]
  cases t with
  | nat n => simp [lengthEvent,qNatEq_all,emptyV,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,emptyV,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil =>
      simp [lengthEvent,qNatEq,emptyV,cmp_nat,bridge]
      cases program.value 0 [a] <;> simp [cmp,bridge]
      rename_i v
      cases v <;> simp [cmp,bridge,Value.none,option]
      rename_i n
      by_cases hn:n=0 <;> simp [hn,bridge,cmp]
    | cons b bs => simp [lengthEvent,qNatEq,emptyV,cmp_nat]

theorem valid_other (v : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 12 [v] = some (.nat 0) := by
  rw [f_valid_value,body_f_valid];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem pair_tail_yes {a t : Value} (h : program.value 12 [.tuple [a,t]] = some (.nat 1)) :
    (∃ i, a=z i) ∧ program.value 12 [t] = some (.nat 1) := by
  rw [valid_pair] at h
  cases hz : decZ a with
  | none => simp [hz] at h
  | some i =>
    refine ⟨⟨i,(decZ_exact a i).1 hz⟩,?_⟩
    simp only [hz,Option.isSome_some,ite_true] at h
    cases hw : program.value 12 [t] with
    | none => simp [hw] at h
    | some w =>
      rw [hw] at h
      cases w <;> simp [cmp,Value.none] at h
      rename_i n
      by_cases hn:n=1
      · subst n; rfl
      · simp [hn] at h

/-- The arbitrary input success guard extracts the SAME canonical linked representation.
Recursion descends through strict Value.sizeOf; finite malformed values cannot spoof the tail. -/
theorem valid_extract (v : Value) (h : program.value 12 [v] = some (.nat 1)) :
    ∃ as : List Int, v=pl as ∧ Canon as := by
  by_cases h0 : v=.tuple []
  · exact ⟨[],h0,Or.inl rfl⟩
  by_cases h2 : ∃ a t, v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨⟨i,rfl⟩,ht⟩ := pair_tail_yes h
    obtain ⟨as,rfl,_⟩ := valid_extract t ht
    refine ⟨i::as,rfl,?_⟩
    have hv := validTyped (i::as)
    change program.value 12 [.tuple [z i,pl as]] = _ at hv
    rw [h] at hv
    by_cases hc : Canon (i::as)
    · exact hc
    · simp [hc] at hv
  · have he : program.value 12 [v] = some (.nat 0) := valid_other v h0 (by
      intro a t ha; exact h2 ⟨a,t,ha⟩)
    rw [h] at he
    cases he
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

#print axioms valid_extract
end LoomE3.Poly12.IntList
