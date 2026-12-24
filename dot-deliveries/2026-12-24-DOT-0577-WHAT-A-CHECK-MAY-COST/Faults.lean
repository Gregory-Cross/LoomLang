import Init
/- Six exact counterexamples to weakened formula/composition obligations.
   They are intentionally small and require no evaluator or hypothetical
   host behavior. They do not claim each mutant of loose total bound fails. -/
namespace CheckerCostFaults
-- F1. Omit the paid call fee: no argument or body cost can pay for (1,0).
example : ¬(0+1+0 ≤ 0+0 : Prop) := by decide
-- F2. Omit the terminal visit: a zero-turn loop still has a terminal quote.
example : ¬(0*17+3 ≤ 0*17 : Prop) := by decide
-- F3. Use binary exponent width with an unchanged exponent (e≤2^(D+1)
-- rather than strict <). Halving at exact boundary disproves the claim.
example : ¬((2^(2+1):Nat)/2 < 2^2) := by decide
-- F4. Allow q=1 in capped-product bit-width turn lemma; it never grows.
example : 1≤(1:Nat) ∧ 1≤1 ∧ 1*1^3≤7 ∧ 7<2^3 ∧ ¬(3<3) := by decide
-- F5. Underestimate funded division schedule by one at maximum b=D,a=2D.
example : ¬((6-3+1)*(3+3)+3*(3+1)+1 ≤ 3*3+7*3+6 : Prop) := by decide
-- F6. Forget tuple arity bits in D: for 8 slots and no natural wider than
-- 1, D=3 would allow length price 4/3, but actual bits(8)=4 gives 5/4.
example : ¬(1+4 ≤ 1+3 : Prop) ∧ ¬(4≤3 : Prop) := by decide
end CheckerCostFaults
