import IterAdd
import CycleData
import IterDomain
namespace Construct
theorem shifted_cycleLen (p:List Nat) (n m x j:Nat)
    (hp:IsPermutation n p) (hx:InRange n x) (hm:0<m) (h:cycleLen p x=m) :
    cycleLen p (iter p j x)=m := by
  obtain ⟨hl,hit,early⟩ := cycleLen_data p x m hm h
  apply cycleLen_first_return _ _ _ hm hl
  · rw [←iter_add,Nat.add_comm,iter_add,hit]
  · intro k hk hkm e
    apply early k hk hkm
    apply iter_inj p n j _ _ hp (iter_closed p n k x hp hx) hx
    rw [←iter_add,Nat.add_comm,iter_add]
    exact e
#print axioms shifted_cycleLen
end Construct
