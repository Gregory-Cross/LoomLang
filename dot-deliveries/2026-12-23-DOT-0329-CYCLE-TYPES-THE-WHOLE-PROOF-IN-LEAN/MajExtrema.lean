import MajLast
namespace Construct

theorem major_snoc_min (xs : List Nat) (x : Nat) (h : ∀ y ∈ xs, x < y) :
    majorIndex (xs ++ [x]) = majorIndex xs + xs.length := by
  cases xs with
  | nil => rfl
  | cons a xs =>
    have H : ∃ y, lastFrom none (a::xs) = some y := lastFrom_some xs a
    obtain ⟨y,hy⟩ := H
    have hn : none ≠ some y := Option.noConfusion
    have hm : y ∈ a::xs := (lastFrom_origin (a::xs) none y hy).resolve_right hn
    have hh := h y hm
    unfold majorIndex
    rw [maj_snoc_scan, hy]
    change majScan none 0 (a::xs) + (if x < y then 0+(a::xs).length else 0) = _
    rw [if_pos hh, Nat.zero_add]

theorem major_snoc_max (xs : List Nat) (x : Nat) (h : ∀ y ∈ xs, y < x) :
    majorIndex (xs ++ [x]) = majorIndex xs := by
  cases xs with
  | nil => rfl
  | cons a xs =>
    have H : ∃ y, lastFrom none (a::xs) = some y := lastFrom_some xs a
    obtain ⟨y,hy⟩ := H
    have hn : none ≠ some y := Option.noConfusion
    have hm : y ∈ a::xs := (lastFrom_origin (a::xs) none y hy).resolve_right hn
    have hh := h y hm
    unfold majorIndex
    rw [maj_snoc_scan, hy]
    change majScan none 0 (a::xs) + (if x < y then 0+(a::xs).length else 0) = _
    rw [if_neg (Nat.not_lt_of_ge (Nat.le_of_lt hh)), Nat.add_zero]
#print axioms major_snoc_min
#print axioms major_snoc_max
end Construct
