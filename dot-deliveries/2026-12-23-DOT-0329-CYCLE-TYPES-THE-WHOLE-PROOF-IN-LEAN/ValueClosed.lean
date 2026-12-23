import ReflectTwice
namespace Construct
theorem value_closed (p:List Nat) (n i:Nat) (hp:IsPermutation n p) (hi:InRange n i) : InRange n (value p i) := by
  have hb:i-1<p.length := by unfold InRange at hi; rw [hp.1]; omega
  unfold value
  rw [List.getElem?_eq_getElem hb]
  exact hp.2.2 _ (List.getElem_mem hb)

#print axioms value_closed
end Construct
