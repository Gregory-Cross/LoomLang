import TwoCountDefs
import PointNodup
namespace Construct

theorem part_two_length (m id : Nat) : ((partPoints m id).filter isTwo).length = if m=2 then 2 else 0 := by
  rw [partPoints_map,List.filter_map]
  have hf : (List.range m).filter (isTwo ∘ pointAt m id) = (List.range m).filter (fun _ => m == 2) := by
    apply List.filter_congr
    intro i hi
    exact pointAt_isTwo m id i
  rw [hf,List.length_map]
  by_cases h : m=2
  · subst m; rfl
  · have hz : (List.range m).filter (fun _ => m==2) = [] := List.filter_eq_nil_iff.mpr (by
      intro i hi hh
      exact h (beq_iff_eq.mp hh))
    rw [hz,if_neg h]; rfl

theorem all_two_length (parts : List Nat) (id : Nat) : ((allPoints parts id).filter isTwo).length = 2*twoCount parts := by
  induction parts generalizing id with
  | nil => rfl
  | cons m ms ih =>
    change ((partPoints m id ++ allPoints ms (id+1)).filter isTwo).length = 2*twoCount (m::ms)
    rw [List.filter_append,List.length_append,part_two_length,ih]
    unfold twoCount
    rw [List.filter_cons]
    by_cases h : m=2
    · simp only [h,beq_self_eq_true,if_pos rfl,if_true,List.length_cons]
      omega
    · simp only [h,beq_iff_eq,if_neg h,if_false,Nat.zero_add]

theorem twos_even (parts : List Nat) : (twos parts).length = 2*twoCount parts := by
  unfold twos
  have hp : List.Perm ((points parts).filter isTwo) ((allPoints parts 0).filter isTwo) := (points_perm parts).filter isTwo
  rw [hp.length_eq,all_two_length]
#print axioms part_two_length
#print axioms all_two_length
#print axioms twos_even
end Construct
