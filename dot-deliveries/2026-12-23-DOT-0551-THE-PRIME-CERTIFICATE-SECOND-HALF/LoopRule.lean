import PrimeProgram
namespace LoomE3.ShelfPrime
/-- General well-founded paid helper: the contract includes an exact cost
witness, so the IH may be used via computes_call in each source branch. Unlike
a loop over fixed costs, recursive branches may alter all arguments and price. -/
theorem paidRecursive {A : Type} (rank : A → Nat) (Good : A → Prop)
    (Contract : A → Pair → Prop)
    (step : ∀ a, Good a →
      (∀ b, Good b → rank b < rank a → ∃ p, Contract b p) →
      ∃ p, Contract a p) :
    ∀ a, Good a → ∃ p, Contract a p := by
  intro a ha
  induction h : rank a using Nat.strongRecOn generalizing a with
  | ind m ih =>
    apply step a ha
    intro b hb hlt
    exact ih (rank b) (by omega) b hb rfl
#print axioms paidRecursive
end LoomE3.ShelfPrime
