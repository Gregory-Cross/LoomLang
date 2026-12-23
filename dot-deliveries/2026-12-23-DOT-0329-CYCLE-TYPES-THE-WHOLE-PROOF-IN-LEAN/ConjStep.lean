import BitConj
import ValueClosed
namespace Construct

theorem conj_step (w p:List Nat) (n i:Nat) (hw:IsPermutation n w) (hi:InRange n i) (h:BitConjugate w p) :
    value p (reflect n (value w i))=reflect n i := by
  have hb:i-1<w.length := by unfold InRange at hi; rw [hw.1]; omega
  have q:=h (i-1) hb
  rw [hw.1] at q
  have e:n-(i-1)=reflect n i := by unfold InRange reflect at *; omega
  have hv:=value_closed w n i hw hi
  have e2:reflect n (value w i)-1=n-value w i := by unfold InRange reflect at *; omega
  change p[reflect n (value w i)-1]?.getD 0=reflect n i
  rw [e2]
  change p[n-value w i]?.getD 0=reflect n i
  rw [e] at q
  change p[n-value w i]?=some (reflect n i) at q
  rw [q]
  rfl
#print axioms conj_step
end Construct
