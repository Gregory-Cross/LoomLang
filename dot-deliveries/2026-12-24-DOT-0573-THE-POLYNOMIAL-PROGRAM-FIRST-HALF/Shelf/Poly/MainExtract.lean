import Shelf.Poly.Monic
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def ans (j : Nat) : Value := .case ⟨"answer",3⟩ j .empty

theorem main_pair {x : Value} {j : Nat}
    (h : program.value 11 [x] = some (ans j)) :
    ∃ f cert, x=.tuple [f,cert] ∧ program.value 15 [f]=some (.nat 1) ∧
      program.value 49 [f,cert]=some (ans j) := by
  rw [main_value,body_main] at h
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_len, ev_get,ev_cmp,evs,evArms,
    Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases x with
  | nat n => simp [lengthEvent,qNatEq_all,Value.none,cmp_nat,ans] at h
  | case c k w => simp [lengthEvent,qNatEq_all,Value.none,cmp_nat,ans] at h
  | tuple vs =>
    cases vs with
    | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
    | cons f fs =>
      cases fs with
      | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
      | cons cert rest =>
        cases rest with
        | nil =>
          simp [lengthEvent,qNatEq,cmp_nat,getEvent] at h
          cases hm : program.value 15 [f] with
          | none => simp [hm] at h
          | some w =>
            rw [hm] at h
            cases w <;> simp [cmp,ans,Value.none,option] at h
            rename_i n
            by_cases he : n=1
            · subst n; simp at h
              exact ⟨f,cert,rfl,hm,h⟩
            · simp [he,ans] at h
        | cons a as =>
          have hl : (f::cert::a::as).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,hl,cmp_nat,ans] at h

theorem main_monic {x : Value} {j : Nat} (h : program.value 11 [x] = some (ans j)) :
    ∃ as : List Int, ∃ cert,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      program.value 49 [pl as,cert]=some (ans j) := by
  obtain ⟨f,cert,rfl,hm,hc⟩ := main_pair h
  obtain ⟨as,rfl,hn,hl⟩ := monic_extract hm
  exact ⟨as,cert,rfl,hn,hl,hc⟩

theorem run_monic {x σ k o j} (h : Runs program σ x k o) (hr : o.result=.returned (ans j)) :
    ∃ as : List Int, ∃ cert, x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      program.value 49 [pl as,cert]=some (ans j) := by
  exact main_monic (value_of_run h hr)

#print axioms run_monic
end LoomE3.Poly12.IntList
