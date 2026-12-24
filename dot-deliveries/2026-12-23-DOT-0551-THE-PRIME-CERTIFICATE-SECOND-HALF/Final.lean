import Tree
import CheckEntry
namespace LoomE3.ShelfPrime
open _root_.ShelfPrime

/-- Constructive direction: on a finite source-shaped tree satisfying the
arithmetic guards, exact paid whole-program return and mathematical primality. -/
theorem treeGoodReturns (n : Nat) (cert : Value) (hg : TreeGood n cert) :
    PrimeNat n ∧ ∃ cost, Returns program (question n cert) yes cost := by
  obtain ⟨hm,c,hc⟩ := treeResult hg
  have hn := acceptedPrime hm
  obtain ⟨p,hp⟩ := checkFromPrime1 n cert c (by have := hn.1; omega) hc
  exact ⟨hn,_,program_returns_whole rfl rfl hp⟩

/-- No interruption or grant premise in the successful-run implication, but
the *input tree* premise remains. This is weaker than full universal soundness. -/
theorem verifiedTreeRun (n : Nat) (cert : Value) (hg : TreeGood n cert) :
    ∃ cost, PrimeNat n ∧
      (∀ σ grant out w, Runs program σ (question n cert) grant out →
        out.result = .returned w → w=yes ∧ total out.trace=cost) ∧
      (∃ out, Runs program none (question n cert) cost out ∧ out.result=.returned yes) := by
  obtain ⟨hn,cost,h⟩ := treeGoodReturns n cert hg
  refine ⟨cost,hn,?_,?_⟩
  · intro σ k o w hr hv
    rcases runs_without_schedule hr with ⟨i,out,hi⟩|h0
    · rw [hv] at hi; cases hi
    · obtain ⟨o',ho',hu,hgood,hbad⟩ := h k
      obtain rfl := hu o h0
      by_cases hk : cost ≤ k
      · have h' := hgood hk
        rw [hv] at h'
        exact ⟨End.returned.inj h'.1,h'.2.1⟩
      · obtain ⟨r,hr,_⟩ := hbad hk
        rw [hv] at hr; cases hr
  · obtain ⟨o,ho,_,hg,_⟩ := h cost
    exact ⟨o,ho,(hg ⟨Nat.le_refl _,Nat.le_refl _⟩).1⟩

/-- The last OPEN extraction obligation: intrinsic tree predicates from a
returned yes, with no well-formed proof-tree assumption on arbitrary inputs. -/
def ExtractTreeGood : Prop :=
  ∀ v σ grant out, Runs program σ v grant out → out.result=.returned yes →
    ∃ n cert, v=question n cert ∧ TreeGood n cert

theorem fullSoundnessConditional (extract : ExtractTreeGood) :
    ∀ v σ grant out, Runs program σ v grant out → out.result=.returned yes →
      ∃ n cert, v=question n cert ∧ PrimeNat n := by
  intro v σ grant out hr hy
  obtain ⟨n,cert,hv,hg⟩ := extract v σ grant out hr hy
  exact ⟨n,cert,hv,treeGoodPrime n cert hg⟩

#print axioms treeGoodReturns
#print axioms verifiedTreeRun
#print axioms fullSoundnessConditional
end LoomE3.ShelfPrime
