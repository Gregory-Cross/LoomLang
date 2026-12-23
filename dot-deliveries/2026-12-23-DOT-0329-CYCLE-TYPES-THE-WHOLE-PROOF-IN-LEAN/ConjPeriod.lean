import ConjIter
namespace Construct

theorem conjugate_period (w p:List Nat) (n k i:Nat) (hw:IsPermutation n w) (hp:IsPermutation n p)
    (hi:InRange n i) (h:BitConjugate w p) : iter w k (reflect n i)=reflect n i ↔ iter p k i=i := by
  have hr := reflect_closed n i hi
  have e := conj_iter w p n k (reflect n i) hw hr h
  rw [reflect_twice n i hi] at e
  constructor
  · intro h0
    rw [h0,reflect_twice n i hi] at e
    exact e
  · intro h0
    have he : reflect n (iter w k (reflect n i))=i := by
      apply iter_inj p n k _ _ hp (reflect_closed n _ (iter_closed w n k _ hw hr)) hi
      rw [e,h0]
    apply reflect_injective n _ _ (iter_closed w n k _ hw hr) hr
    rw [he,reflect_twice n i hi]
#print axioms conjugate_period
end Construct
