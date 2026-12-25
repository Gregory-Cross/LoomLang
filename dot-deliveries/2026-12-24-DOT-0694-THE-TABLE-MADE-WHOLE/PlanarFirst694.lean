import Shelf.Planar.Reads
namespace LoomE3.ShelfPlanar
theorem count_bound694 (p : Nat → Prop) [DecidablePred p] (l : Nat) :
    count p l ≤ l := by
  induction l with
  | zero => exact Nat.le_refl _
  | succ l ih =>
    rw [show l+1=Nat.succ l by rfl, count_succ]
    split <;> omega

/-- Checked result-width premise for the edge counter on the actual source.
It does not claim a price; the next step is a BCall/Computes induction. -/
theorem countE_result_width694 {A : Value} {n : Nat}
    (hA : ∀ u, u < n → A⟦u⟧⟦0⟧ = .nat (root A u))
    {E : List (Nat × Nat)} (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n) (i B : Nat)
    (hB : bits E.length ≤ B) :
    ∃ z, program.value 2 [A,graph E,.nat E.length,.nat i,.nat 0,.nat 0]=some (.nat z) ∧
      z≤E.length ∧ bits z≤B := by
  let z := count (fun e => root A (tail E (2*e)) = i) E.length
  have hz : z≤E.length := count_bound694 _ _
  exact ⟨z,countE_value hA hE i,hz,Nat.le_trans (bits_mono hz) hB⟩

/-- Numerical invariant for subsequent loop induction, independent of the
truth of the root assignment. -/
theorem count_step_width694 (l j c B : Nat) (hj : j<l) (hc : c≤j)
    (hB : bits l≤B) (e : Bool) :
    c+(if e then 1 else 0)≤j+1 ∧
    bits (j+1)≤B ∧ bits (c+(if e then 1 else 0))≤B := by
  cases e <;> simp only [Bool.false_eq_true, ite_false, ite_true, Nat.add_zero] <;>
    constructor <;> first | omega | constructor
  all_goals exact Nat.le_trans (bits_mono (by omega)) hB
end LoomE3.ShelfPlanar
#print axioms LoomE3.ShelfPlanar.count_bound694
#print axioms LoomE3.ShelfPlanar.countE_result_width694
#print axioms LoomE3.ShelfPlanar.count_step_width694
