import Shelf4.Proth.Meaning
import Shelf4.Proth.Math
namespace LoomE4.ProthShelf
open LoomE4 ProthGenerated

theorem prothYes {x σ k o} (h : Runs program σ x k o) (hr : o.result=.returned (.nat 1)) :
  ∃ n c e a:Nat, x=input n c e a ∧ Good n c e a ∧ LoomE3.ShelfPrime.PrimeNat n := by
  have hv:=value_of_run h hr
  obtain ⟨n,c,e,a,hx,hg⟩:=(value_yes x).1 hv
  exact ⟨n,c,e,a,hx,hg,LoomE3.ShelfPrime.proth n c e a hg.1 hg.2.1 hg.2.2.1 hg.2.2.2.1 hg.2.2.2.2.1 hg.2.2.2.2.2.1 hg.2.2.2.2.2.2.1 hg.2.2.2.2.2.2.2⟩

theorem yes_iff_good (x:Value) :
    (∃ σ k o,Runs program σ x k o ∧ o.result=.returned (.nat 1)) ↔
    ∃ n c e a:Nat,x=input n c e a ∧ Good n c e a := by
  rw [←value_iff_run]
  exact value_yes x

#print axioms prothYes
#print axioms yes_iff_good
end LoomE4.ProthShelf
