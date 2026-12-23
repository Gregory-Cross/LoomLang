import PeakTwoIndex
import TwoBlock
import TwoNoFixed
namespace Construct
open SignedOrder

theorem successor_two_def (parts : List Nat) (p : Point) (h : negativeTwo p = true) :
    successor parts p = (orderedTwos parts)[revPair (twoCount parts) (twoIndex parts p)]?.getD p := by
  cases p <;> try contradiction
  rename_i id side
  change (orderedTwos parts)[(orderedTwos parts).length - 1 - twoIndex parts (.two id side)]?.getD (.two id side) = _
  unfold revPair
  rw [orderedTwos_even]

theorem two_successor_index (parts : List Nat) (p : Point) (hp : p∈orderedTwos parts) :
    successor parts p ∈ orderedTwos parts ∧
    twoIndex parts (successor parts p) = revPair (twoCount parts) (twoIndex parts p) := by
  have htag : negativeTwo p = true := (List.mem_filter.mp hp).2
  have hi := twoIndex_bounds parts p hp
  rw [orderedTwos_even] at hi
  have hj := revPair_inside (twoCount parts) (twoIndex parts p) hi
  have hj' : revPair (twoCount parts) (twoIndex parts p) < (orderedTwos parts).length := by rw [orderedTwos_even]; exact hj
  rw [successor_two_def parts p htag, List.getElem?_eq_getElem hj']
  exact ⟨List.getElem_mem hj',twoIndex_get parts _ hj'⟩

theorem two_successor_period (parts : List Nat) (p : Point) (hp:p∈orderedTwos parts) :
    successor parts (successor parts p) = p ∧ successor parts p ≠ p := by
  have h0 := two_successor_index parts p hp
  have h1 := two_successor_index parts (successor parts p) h0.1
  have hi := twoIndex_bounds parts p hp
  rw [orderedTwos_even] at hi
  have h2 : twoIndex parts (successor parts (successor parts p)) = twoIndex parts p := by
    rw [h1.2,h0.2,revPair_involution _ _ hi]
  constructor
  · have a := twoIndex_lookup parts (successor parts (successor parts p)) h1.1
    have b := twoIndex_lookup parts p hp
    rw [h2] at a
    exact Option.some.inj (a.symm.trans b)
  · intro e
    have he := h0.2
    rw [e] at he
    exact revPair_noFixed _ _ hi he.symm
#print axioms successor_two_def
#print axioms two_successor_index
#print axioms two_successor_period
end Construct
