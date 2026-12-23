import ConjStep
import IterDomain
import IterAdd
namespace Construct

theorem conj_iter (w p:List Nat) (n k i:Nat) (hw:IsPermutation n w) (hi:InRange n i) (h:BitConjugate w p) :
    iter p k (reflect n (iter w k i))=reflect n i := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change iter p (k+1) (reflect n (value w (iter w k i)))=reflect n i
    rw [iter_add]
    change iter p k (value p (reflect n (value w (iter w k i))))=reflect n i
    rw [conj_step w p n _ hw (iter_closed w n k i hw hi) h]
    exact ih
#print axioms conj_iter
end Construct
