import TwoOrderBase
import KeyInject
namespace Construct
theorem twoIndex_le_key (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈orderedTwos parts)
    (h:twoIndex parts p < twoIndex parts q) : compare (key p) (key q) != .gt := by
  have e := (List.pairwise_iff_getElem.mp (two_sorted parts)) (twoIndex parts p) (twoIndex parts q)
     (twoIndex_bounds parts p hp) (twoIndex_bounds parts q hq) h
  rw [twoIndex_read parts p hp,twoIndex_read parts q hq] at e
  exact e

theorem twoIndex_lt_key_lt (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈orderedTwos parts)
    (h:twoIndex parts p < twoIndex parts q) : compare (key p) (key q) = .lt := by
  have hs := twoIndex_le_key parts p q hp hq h
  cases e : compare (key p) (key q) with
  | lt => rfl
  | eq =>
    have he := key_injective p q (Std.LawfulEqOrd.eq_of_compare e)
    subst q
    exact False.elim (Nat.lt_irrefl _ h)
  | gt => rw [e] at hs; contradiction


#print axioms twoIndex_le_key
#print axioms twoIndex_lt_key_lt
end Construct
