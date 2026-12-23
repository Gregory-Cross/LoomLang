import MajScan
namespace Construct

theorem lastFrom_origin (xs : List Nat) (prev : Option Nat) (y : Nat)
    (h : lastFrom prev xs = some y) : y ∈ xs ∨ prev = some y := by
  induction xs generalizing prev with
  | nil => exact Or.inr h
  | cons a xs ih =>
    have r := ih (some a) h
    cases r with
    | inl hm => exact Or.inl (List.mem_cons_of_mem a hm)
    | inr he =>
      have e : a = y := Option.some.inj he
      subst y
      exact Or.inl List.mem_cons_self

theorem lastFrom_some (xs : List Nat) (p : Nat) : ∃ y, lastFrom (some p) xs = some y := by
  induction xs generalizing p with
  | nil => exact ⟨p,rfl⟩
  | cons a xs ih => exact ih a
#print axioms lastFrom_origin
#print axioms lastFrom_some
end Construct
