import Shelf4.Cost.WholePrice
import Shelf4.Prime.Proved
/-
What the allowance `bound x` is good for: with it, or with any larger one, program 08 ends with its answer, right certificates get the yes,
and no other input does. `bound` is a formula in the size of the input (`Shelf4/Cost/Size.lean`); no price of a run occurs in it.
-/
namespace LoomE4.Cost
open LoomE4.ShelfPrime
set_option maxRecDepth 100000

/-- **An allowance that covers the formula is enough**: without a schedule there is a run, and only one; it returns a value and is neither
refused nor stopped; and the value is the yes exactly if the input is a question with a right certificate. -/
theorem enough (x : Value) (hx : x.ok program = true) (k : Pair) (hk : bound x ≤ k) :
    ∃ v o, Runs program none x k o ∧ (∀ o', Runs program none x k o' → o' = o) ∧ o.result = .returned v ∧ total o.trace ≤ bound x ∧
      k = total o.trace + o.bal ∧ (v = yes ↔ ∃ n c, x = question n c ∧ Good n c) := by
  obtain ⟨v, p, o, h, hr, ht, hp, hb, hu⟩ := whole x hx k hk
  subst ht
  refine ⟨v, o, h, hu, hr, hp, hb, fun hv => (yes_iff_good x).1 ⟨none, k, o, h, hv ▸ hr⟩, fun hg => ?_⟩
  obtain ⟨σ, k', o', h', hy⟩ := (yes_iff_good x).2 hg
  exact Option.some.inj ((value_of_run h hr).symm.trans (value_of_run h' hy))

/-- So a right certificate gets its yes from the formula's allowance. -/
theorem enough_good {n : Nat} {c : Value} (h : Good n c) (k : Pair) (hk : bound (question n c) ≤ k) :
    ∃ o, Runs program none (question n c) k o ∧ o.result = .returned yes := by
  have hx : (question n c).ok program = true := by rw [← enters_prime]; exact enters_good h
  obtain ⟨v, o, hr, _, hv, _, _, hy⟩ := enough _ hx k hk
  exact ⟨o, hr, (hy.2 ⟨n, c, rfl, h⟩) ▸ hv⟩

/-- The two inputs of the shelf: the formula gives both 14301 work and 978 construction; they cost 5734, 383 and 819, 61. -/
theorem bound7 : bound (question 7 cert7) = ⟨14301, 978⟩ ∧ bound (question 7 wrong7) = ⟨14301, 978⟩ := by decide +kernel

end LoomE4.Cost
