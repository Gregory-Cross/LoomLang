import Shelf.Poly.Degrees
namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

def excludeDegree (rows : List (Nat × List (List Nat))) (n k : Nat) : Bool :=
  if 2*k≤n then
    !allDegree rows k && excludeDegree rows n (k+1)
  else true
termination_by n+1-k
decreasing_by omega

theorem excludeVal (rows : List (Nat × List (List Nat))) (n k : Nat) :
    program.value 47 [rl rows,.nat n,.nat k] = some (natBool (excludeDegree rows n k)) := by
  rw [f_exclude_value,body_f_exclude];read
  simp only [add_nat,cmp_nat,allVal,Option.bind_some,natBool]
  rw [excludeDegree]
  by_cases h:2*k≤n
  · have ih := excludeVal rows n (k+1)
    simp only [ih,natBool,h,ite_true]
    cases h' : allDegree rows k <;> simp [h',cmp_nat]
    all_goals by_cases hlt:k+k<n <;> by_cases he:k+k=n <;> try omega <;> simp [hlt,he]
  · have hn : ¬k+k<n := by omega
    have he : k+k≠n := by omega
    simp [h,hn,he]
termination_by n+1-k
decreasing_by omega

theorem exclude_iff (rows : List (Nat × List (List Nat))) (n k : Nat) :
    excludeDegree rows n k=true ↔ ∀ j, k≤j → 2*j≤n → allDegree rows j=false := by
  rw [excludeDegree]
  by_cases h:2*k≤n
  · simp only [h,ite_true,Bool.and_eq_true,Bool.not_eq_true,exclude_iff rows n (k+1)]
    constructor
    · rintro ⟨ha,hb⟩ j hj hn
      by_cases he:j=k
      · subst j; simpa using ha
      · exact hb j (by omega) hn
    · intro h'
      exact ⟨by simpa using h' k (Nat.le_refl _) h,fun j hj hn=>h' j (by omega) hn⟩
  · simp [h]
    intro j hj hn
    omega
termination_by n+1-k
decreasing_by omega

#print axioms excludeVal
#print axioms exclude_iff
end LoomE3.Poly12
