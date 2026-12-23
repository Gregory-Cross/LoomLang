import Construct
namespace Construct

-- Cycle order A,B,Z(m-2),...,Z(1). Only m≥3 and phase j<m asserted.
def cycleAt (m id j : Nat) : Point :=
  if j == 0 then .a m id else if j == 1 then .b m id else .zero m id (m-j)
def cyclePhase (m : Nat) : Point → Nat
  | .a _ _ => 0
  | .b _ _ => 1
  | .zero _ _ r => m-r
  | _ => 0

def phaseNext : Point → Point
  | .a m id => .b m id
  | .b m id => .zero m id (m-2)
  | .zero m id r => if r == 1 then .a m id else .zero m id (r-1)
  | p => p

theorem cycleAt_phase (m id j : Nat) (hj : j < m) : cyclePhase m (cycleAt m id j) = j := by
  unfold cycleAt
  by_cases h0 : j=0
  · subst j; rfl
  by_cases h1 : j=1
  · subst j; rfl
  simp only [beq_iff_eq,if_neg h0,if_neg h1,cyclePhase]
  exact Nat.sub_sub_self (Nat.le_of_lt hj)

theorem cycleAt_inj (m id i j : Nat) (hi : i<m) (hj : j<m) (h : cycleAt m id i = cycleAt m id j) : i=j := by
  have he := congrArg (cyclePhase m) h
  rw [cycleAt_phase m id i hi,cycleAt_phase m id j hj] at he
  exact he
#print axioms cycleAt_phase
#print axioms cycleAt_inj
end Construct
