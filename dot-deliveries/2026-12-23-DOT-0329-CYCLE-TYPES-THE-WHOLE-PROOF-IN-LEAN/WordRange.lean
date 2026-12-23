import Construct
namespace Construct

theorem interval_range (bs : List Bool) :
    ∀ x ∈ intervalWord bs, 1 ≤ x ∧ x ≤ (intervalWord bs).length := by
  induction bs with
  | nil => intro x h; contradiction
  | cons b bs ih =>
    intro x hx
    cases b with
    | false =>
      change x ∈ intervalWord bs ++ [(intervalWord bs).length+1] at hx
      change 1 ≤ x ∧ x ≤ (intervalWord bs ++ [(intervalWord bs).length+1]).length
      rw [List.length_append]
      change 1 ≤ x ∧ x ≤ (intervalWord bs).length+1
      rcases List.mem_append.mp hx with h | h
      · have h0 := ih x h
        exact ⟨h0.1, Nat.le_trans h0.2 (Nat.le_succ _)⟩
      · have e : x = (intervalWord bs).length+1 := List.mem_singleton.mp h
        subst x
        exact ⟨Nat.succ_pos _, Nat.le_refl _⟩
    | true =>
      change x ∈ (intervalWord bs).map Nat.succ ++ [1] at hx
      change 1 ≤ x ∧ x ≤ ((intervalWord bs).map Nat.succ ++ [1]).length
      rw [List.length_append,List.length_map]
      change 1 ≤ x ∧ x ≤ (intervalWord bs).length+1
      rcases List.mem_append.mp hx with h | h
      · obtain ⟨y,hy,rfl⟩ := List.mem_map.mp h
        have h0 := ih y hy
        exact ⟨Nat.succ_pos _, Nat.succ_le_succ h0.2⟩
      · have e : x = 1 := List.mem_singleton.mp h
        subst x
        exact ⟨Nat.le_refl _, Nat.succ_pos _⟩
#print axioms interval_range
end Construct
