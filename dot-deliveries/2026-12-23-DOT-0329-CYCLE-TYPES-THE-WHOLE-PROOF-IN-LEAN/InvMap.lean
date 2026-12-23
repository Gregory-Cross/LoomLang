import Construct
namespace Construct

theorem inv_map_succ (xs : List Nat) :
    inversionNumber (xs.map Nat.succ) = inversionNumber xs := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    change (List.filter (fun y => decide (y < a.succ)) (xs.map Nat.succ)).length +
      inversionNumber (xs.map Nat.succ) =
      (List.filter (fun y => decide (y < a)) xs).length + inversionNumber xs
    rw [ih, List.filter_map, List.length_map]
    have hf : xs.filter ((fun y => decide (y < a.succ)) ∘ Nat.succ) =
      xs.filter (fun y => decide (y < a)) := by
      apply List.filter_congr
      intro y hy
      change decide (y.succ < a.succ) = decide (y < a)
      simp only [Nat.succ_lt_succ_iff]
    rw [hf]
#print axioms inv_map_succ
end Construct
