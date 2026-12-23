import PeakTwoIndex
import SortedPoints
namespace Construct
theorem two_sorted (parts:List Nat) :
    (orderedTwos parts).Pairwise (fun x y => compare (key x) (key y) != .gt) :=
  List.Pairwise.filter negativeTwo (points_sorted parts)

theorem twoIndex_read (parts:List Nat) (p:Point) (hp:p∈orderedTwos parts) :
    (orderedTwos parts)[twoIndex parts p]'(twoIndex_bounds parts p hp) = p :=
  Option.some.inj ((List.getElem?_eq_getElem (twoIndex_bounds parts p hp)).symm.trans (twoIndex_lookup parts p hp))

theorem twoIndex_injective (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈orderedTwos parts)
    (h:twoIndex parts p=twoIndex parts q) : p=q := by
  have ep := twoIndex_lookup parts p hp
  have eq := twoIndex_lookup parts q hq
  rw [h] at ep
  exact Option.some.inj (ep.symm.trans eq)


#print axioms two_sorted
#print axioms twoIndex_read
#print axioms twoIndex_injective
end Construct
