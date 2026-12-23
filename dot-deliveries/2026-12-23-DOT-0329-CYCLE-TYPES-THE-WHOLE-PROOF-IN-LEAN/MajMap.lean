import Construct
namespace Construct

theorem contribution_map_succ (prev : Option Nat) (i x : Nat) :
    contribution (prev.map Nat.succ) i (Nat.succ x) = contribution prev i x := by
  cases prev with
  | none => rfl
  | some y =>
    change (if x.succ < y.succ then i else 0) = (if x < y then i else 0)
    simp only [Nat.succ_lt_succ_iff]

theorem maj_map_succ_scan (xs : List Nat) (prev : Option Nat) (i : Nat) :
    majScan (prev.map Nat.succ) i (xs.map Nat.succ) = majScan prev i xs := by
  induction xs generalizing prev i with
  | nil => rfl
  | cons a xs ih =>
    change contribution (prev.map Nat.succ) i (Nat.succ a) + majScan (some (Nat.succ a)) (i+1) (xs.map Nat.succ) =
      contribution prev i a + majScan (some a) (i+1) xs
    rw [contribution_map_succ]
    exact congrArg (fun v => contribution prev i a+v) (ih (some a) (i+1))

theorem maj_map_succ (xs : List Nat) : majorIndex (xs.map Nat.succ) = majorIndex xs :=
  maj_map_succ_scan xs none 0
#print axioms contribution_map_succ
#print axioms maj_map_succ_scan
#print axioms maj_map_succ
end Construct
