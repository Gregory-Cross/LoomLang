import LoomE4.Rules
/-
A cap for a price, and what follows from it for runs that nobody interrupts.
-/
namespace LoomE4.Caps

/-- `c` caps the price of the program on x: no run pays more, whatever its allowance; and from c on every run returns, always the same value. -/
def Capped (P : Program) (x : Value) (c : Pair) : Prop :=
  (∀ k o, Runs P none x k o → total o.trace ≤ c) ∧ ∃ v, ∀ k, c ≤ k → (∃ o, Runs P none x k o) ∧ ∀ o, Runs P none x k o → o.result = .returned v

theorem capped_of_returns {P : Program} {x v : Value} {p c : Pair} (hr : Returns P x v p) (hc : p ≤ c) : Capped P x c := by
  refine ⟨fun k o ho => ?_, v, fun k hk => ?_⟩
  · obtain ⟨o', _, hu, hyes, hno⟩ := hr k
    cases hu o ho
    by_cases hk : p ≤ k
    · rw [(hyes hk).2.1]; exact hc
    · obtain ⟨r, he, _⟩ := hno hk
      have hb := (refused_below_price ho he hr.price).1
      exact ⟨Nat.le_trans hb.1 hc.1, Nat.le_trans hb.2 hc.2⟩
  · obtain ⟨o', ho', hu, hyes, _⟩ := hr k
    have h := (hyes ⟨Nat.le_trans hc.1 hk.1, Nat.le_trans hc.2 hk.2⟩).1
    exact ⟨⟨o', ho'⟩, fun o ho => by cases hu o ho; exact h⟩

/-- The largest of some numbers, 0 if there are none. -/
def maxOf (l : List Nat) : Nat := l.foldr max 0
theorem le_maxOf {l : List Nat} {x : Nat} (h : x ∈ l) : x ≤ maxOf l := by
  induction l with
  | nil => cases h
  | cons a l ih =>
    simp only [maxOf, List.foldr_cons]
    rcases List.mem_cons.1 h with rfl | h
    · exact Nat.le_max_left _ _
    · exact Nat.le_trans (ih h) (Nat.le_max_right _ _)
theorem maxOf_le {l : List Nat} {b : Nat} (h : ∀ x ∈ l, x ≤ b) : maxOf l ≤ b := by
  induction l with
  | nil => exact Nat.zero_le _
  | cons a l ih => exact Nat.max_le.2 ⟨h a (by simp), ih fun x hx => h x (by simp [hx])⟩
end LoomE4.Caps
