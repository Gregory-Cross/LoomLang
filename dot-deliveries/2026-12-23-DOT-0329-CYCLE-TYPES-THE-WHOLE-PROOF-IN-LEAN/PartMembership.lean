import PointNodup
namespace Construct

theorem part_subset_all (parts : List Nat) (base i m : Nat) (h : parts[i]? = some m) :
    ∀ p ∈ partPoints m (base+i), p ∈ allPoints parts base := by
  induction parts generalizing base i with
  | nil => cases i <;> contradiction
  | cons a as ih =>
    intro p hp
    cases i with
    | zero =>
      have e : a=m := Option.some.inj h
      subst m
      change p ∈ partPoints a base ++ allPoints as (base+1)
      rw [Nat.add_zero] at hp
      exact List.mem_append_left _ hp
    | succ i =>
      have h' : as[i]? = some m := h
      have hi : base+(i+1) = (base+1)+i := by omega
      rw [hi] at hp
      change p ∈ partPoints a base ++ allPoints as (base+1)
      exact List.mem_append_right _ (ih (base+1) i h' p hp)

theorem part_subset_points (parts : List Nat) (i m : Nat) (h : parts[i]? = some m) :
    ∀ p ∈ partPoints m i, p ∈ points parts := by
  intro p hp
  have hp' : p ∈ partPoints m (0+i) := by rw [Nat.zero_add]; exact hp
  exact (points_perm parts).mem_iff.mpr (part_subset_all parts 0 i m h p hp')
#print axioms part_subset_all
#print axioms part_subset_points
end Construct
