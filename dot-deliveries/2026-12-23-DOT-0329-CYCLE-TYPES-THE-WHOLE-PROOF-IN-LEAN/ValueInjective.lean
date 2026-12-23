import ValueClosed
namespace Construct
theorem value_inj (p:List Nat) (n x y:Nat) (hp:IsPermutation n p) (hx:InRange n x) (hy:InRange n y)
    (e:value p x=value p y):x=y := by
  have bx:x-1<p.length := by unfold InRange at hx; rw [hp.1]; omega
  have byy:y-1<p.length := by unfold InRange at hy; rw [hp.1]; omega
  unfold value at e
  rw [List.getElem?_eq_getElem bx,List.getElem?_eq_getElem byy] at e
  change p[x-1]=p[y-1] at e
  rcases Nat.lt_trichotomy (x-1) (y-1) with l|l|l
  · exact False.elim ((List.pairwise_iff_getElem.mp hp.2.1) _ _ bx byy l e)
  · unfold InRange at hx hy; omega
  · exact False.elim ((List.pairwise_iff_getElem.mp hp.2.1) _ _ byy bx l e.symm)
#print axioms value_inj
end Construct
