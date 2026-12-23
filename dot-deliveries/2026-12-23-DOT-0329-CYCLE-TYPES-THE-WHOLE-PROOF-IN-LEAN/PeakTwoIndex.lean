import PeakTwoFind
namespace Construct
theorem twoIndex_get (parts : List Nat) (i : Nat) (hi : i < (orderedTwos parts).length) :
    twoIndex parts ((orderedTwos parts)[i]'hi) = i := by
  unfold twoIndex
  apply (List.findIdx_eq hi).mpr
  refine ⟨decide_eq_true rfl,?_⟩
  intro j hj
  have hj' := Nat.lt_trans hj hi
  apply decide_eq_false
  intro e
  have he : (orderedTwos parts)[j]? = (orderedTwos parts)[i]? := by
    rw [List.getElem?_eq_getElem hj',List.getElem?_eq_getElem hi]
    exact congrArg some e
  exact Nat.ne_of_lt hj (List.getElem?_inj hj' (orderedTwos_nodup parts) he)
#print axioms twoIndex_get
end Construct
