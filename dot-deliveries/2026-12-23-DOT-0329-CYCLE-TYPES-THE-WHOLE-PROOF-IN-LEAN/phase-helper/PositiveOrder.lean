import NegativeAA
import NegativeBB
import NegativeAB
import PositiveFZ
import PositiveZZ
namespace Construct

def PositiveValid : Point → Prop
  | .fixed _ => True
  | .zero m _ r => 3 ≤ m ∧ 1 ≤ r ∧ r ≤ m-2
  | _ => False

def NegativeLargeValid : Point → Prop
  | .a m _ | .b m _ => 3 ≤ m
  | _ => False

theorem phase_order_positive (p q : Point) (hp : PositiveValid p) (hq : PositiveValid q)
    (h : compare (key p) (key q) = .lt) :
    compare (key (phaseNext p)) (key (phaseNext q)) = .lt := by
  cases p <;> cases q <;> simp [PositiveValid] at hp hq
  · exact h
  · apply phase_order_fixed_zero
  · simp [key,tuple4_compare_lt] at h
  · exact phase_order_zero_zero _ _ _ _ _ _ hp.2.1 hq.2.1 h

theorem phase_order_negative_large (p q : Point) (hp : NegativeLargeValid p) (hq : NegativeLargeValid q)
    (h : compare (key p) (key q) = .lt) :
    compare (key (phaseNext q)) (key (phaseNext p)) = .lt := by
  cases p <;> cases q <;> simp [NegativeLargeValid] at hp hq
  · exact phase_order_AA _ _ _ _ h
  · apply phase_order_AB
  · simp [key,tuple4_compare_lt] at h
  · exact phase_order_BB _ _ _ _ hp hq h

#print axioms phase_order_positive
#print axioms phase_order_negative_large
end Construct
