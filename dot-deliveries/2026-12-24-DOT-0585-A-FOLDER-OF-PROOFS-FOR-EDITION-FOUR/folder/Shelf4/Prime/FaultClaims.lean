import Shelf4.Prime.Proved
namespace LoomE4.ShelfPrime
open LoomE3.ShelfPrime
-- Two composite witnesses to the weakened source-graph positive outputs.
theorem notPrime4 : ¬ PrimeNat 4 := by
  intro h
  have := h.2 2 ⟨2,rfl⟩
  omega
theorem notPrime9 : ¬ PrimeNat 9 := by
  intro h
  have := h.2 3 ⟨3,rfl⟩
  omega
-- The actual proof rules out every certificate for these values.
theorem healthyNeverYes4 (c:Value) : ¬ ∃ σ k o, Runs program σ (question 4 c) k o ∧ o.result=.returned yes := by
  rintro ⟨σ,k,o,hr,hy⟩
  obtain ⟨n,c',h,hp⟩:=primeRun σ _ k o hr hy
  have hn:n=4:=by injection h with h; injection h with h; injection h with h; omega
  exact notPrime4 (hn ▸ hp)
theorem healthyNeverYes9 (c:Value) : ¬ ∃ σ k o, Runs program σ (question 9 c) k o ∧ o.result=.returned yes := by
  rintro ⟨σ,k,o,hr,hy⟩
  obtain ⟨n,c',h,hp⟩:=primeRun σ _ k o hr hy
  have hn:n=9:=by injection h with h; injection h with h; injection h with h; omega
  exact notPrime9 (hn ▸ hp)
#print axioms healthyNeverYes4
#print axioms healthyNeverYes9
end LoomE4.ShelfPrime
