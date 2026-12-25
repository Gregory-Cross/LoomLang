import QuadGraph678
namespace LoomE4.Poly678
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
def bigA (a b c d : Nat) := a*a+b*b+4*d
def bigB (a b c d : Nat) := 2*(a*b)+4*c
def good (a b c d r : Nat) : Prop :=
  bigA a b c d < bigB a b c d ∨
  bigB a b c d+r*r < bigA a b c d ∧ bigA a b c d < bigB a b c d+(r+1)*(r+1)
instance (a b c d r : Nat) : Decidable (good a b c d r) := inferInstanceAs (Decidable (_ ∨ (_ ∧ _)))
theorem zeroChoice (p : Prop) [Decidable p] : (0 : Nat) ≠ (if p then 1 else 2) := by
  split <;> decide
theorem calcEquation (a b c d r : Nat) :
  program.value 0 [.nat a,.nat b,.nat c,.nat d,.nat r] =
  some (.nat (if good a b c d r then 1 else 0)) := by
  rw [value_plain (d:=calcDef) rfl rfl]
  by_cases h1 : bigA a b c d < bigB a b c d <;>
    by_cases h2 : bigB a b c d+r*r < bigA a b c d <;>
    by_cases h3 : bigA a b c d < bigB a b c d+(r+1)*(r+1) <;>
    unfold bigA bigB at h1 h2 h3 <;>
    simp [calcBody,ev,evArms,evElse,primEvent,orderOf,order,bigA,bigB,good,Value.empty,h1,h2,h3,zeroChoice]
#print axioms calcEquation
end LoomE4.Poly678
