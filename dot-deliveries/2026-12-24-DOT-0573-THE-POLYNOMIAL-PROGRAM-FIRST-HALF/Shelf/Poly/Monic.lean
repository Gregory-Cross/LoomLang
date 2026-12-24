import Shelf.Poly.ShapeExtract
import Shelf.Poly.IntListDischarge
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

theorem monic_valid {v : Value} (h : program.value 15 [v] = some (.nat 1)) :
    program.value 12 [v] = some (.nat 1) := by
  rw [f_monic_value,body_f_monic] at h
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
    ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ] at h
  cases hv : program.value 12 [v] with
  | none => simp [hv] at h
  | some x =>
    rw [hv] at h
    cases x <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases he:n=1
    · subst n; rfl
    · simp [he] at h

theorem monicTyped (as : List Int) :
    program.value 15 [pl as] = some (.nat (if 2≤as.length ∧ as.getLastD 0=1 then 1 else 0)) := by
  have ht := validTyped as
  have h1 : Value.case ⟨"zrow",2⟩ 0 (.nat 1) = z 1 := rfl
  rw [f_monic_value,body_f_monic]
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
    ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ,ht]
  cases as with
  | nil =>
    simp [pl,vl,Value.empty,lengthEvent,qNatEq_all,cmp_nat,Canon,bridge]
  | cons a as =>
    cases as with
    | nil =>
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,getEvent,bridge,Canon]
    | cons b bs =>
      have ht := topVal a (b::bs)
      simp only [pl_cons] at ht
      have hq := zEq cmpLaw ((a::b::bs).getLastD 0) 1
      simp [pl_cons,lengthEvent,qNE20,cmp_nat,getEvent,bridge,ht,h1]
      by_cases hc : Canon (a::b::bs)
      · simp [hc,bridge,cmp_nat]
        simpa [List.getLastD_eq_getLast?,Option.bind_assoc] using hq
      · have hne : (a::b::bs).getLastD 0≠1 := by
          intro hh; exact hc (Or.inr (by omega))
        simp [hc,hne,bridge,cmp_nat,List.getLastD_eq_getLast?] at *
        exact hne

theorem monic_extract {v : Value} (h : program.value 15 [v] = some (.nat 1)) :
    ∃ as : List Int, v=pl as ∧ 2≤as.length ∧ as.getLastD 0=1 := by
  obtain ⟨as,rfl,hc⟩ := valid_extract v (monic_valid h)
  refine ⟨as,rfl,?_⟩
  rw [monicTyped] at h
  split at h
  · assumption
  · cases h

#print axioms monic_extract
end LoomE3.Poly12.IntList
