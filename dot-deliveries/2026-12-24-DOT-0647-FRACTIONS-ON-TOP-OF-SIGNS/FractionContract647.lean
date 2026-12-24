import FractionCalls647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S Good value abs)
open _root_.Fraction647 (Canonical Cross normalize ofTwo plus minus times over compareFrac wholeRest)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000

theorem make_good (n d:S)(hn:Good n)(hd:Good d)(h:0<abs d):
 ∃ f, Called 12 [enc n,enc d] (opV (some f)) (makeCost n d) ∧
 Canonical f ∧ value f.1 * value d = value n * (f.2:Int) := by
 obtain ⟨f,hf,hcan,hval⟩:=_root_.Fraction647.ofTwo_nonzero n d h
 have hc:=called_fromTwo n d hd
 rw [hf] at hc
 exact ⟨f,hc,hcan,hval⟩
theorem make_zero (n d:S)(hd:Good d)(h:abs d=0):
 Called 12 [enc n,enc d] (opV none) (makeCost n d) := by
 have hc:=called_fromTwo n d hd
 rw [_root_.Fraction647.ofTwo_zero n d h] at hc
 exact hc
theorem add_good (x y:F)(hx:Canonical x)(hy:Canonical y):
 Called 14 [fv x,fv y] (fv (plus x y)) (addFracCost x y) ∧
 Canonical (plus x y) ∧
 value (plus x y).1 * ((x.2*y.2:Nat):Int) =
 (value x.1*(y.2:Int)+value y.1*(x.2:Int))*((plus x y).2:Int) :=
 ⟨called_fracAdd x y,_root_.Fraction647.plus_spec x y hx hy⟩
theorem sub_good (x y:F)(hx:Canonical x)(hy:Canonical y):
 Called 15 [fv x,fv y] (fv (minus x y)) (subFracCost x y) ∧
 Canonical (minus x y) ∧
 value (minus x y).1 * ((x.2*y.2:Nat):Int) =
 (value x.1*(y.2:Int)-value y.1*(x.2:Int))*((minus x y).2:Int) :=
 ⟨called_fracSub x y,_root_.Fraction647.minus_spec x y hx hy⟩
theorem mul_good (x y:F)(hx:Canonical x)(hy:Canonical y):
 Called 16 [fv x,fv y] (fv (times x y)) (mulFracCost x y) ∧
 Canonical (times x y) ∧
 value (times x y).1 * ((x.2*y.2:Nat):Int) =
 (value x.1*value y.1)*((times x y).2:Int) :=
 ⟨called_fracMul x y,_root_.Fraction647.times_spec x y hx hy⟩
theorem div_good (x y:F)(hx:Canonical x)(hy:Canonical y)(h:0<abs y.1):
 ∃ f, Called 17 [fv x,fv y] (opV (some f)) (divFracCost x y) ∧
 Canonical f ∧ value f.1 * ((x.2:Int)*value y.1) =
 (value x.1*(y.2:Int))*(f.2:Int) := by
 obtain ⟨f,hf,hcan,hval⟩:=_root_.Fraction647.over_spec x y hx hy h
 have hc:=called_fracDiv x y hy.1
 rw [hf] at hc
 exact ⟨f,hc,hcan,hval⟩
theorem div_zero (x y:F)(hy:Canonical y)(h:abs y.1=0):
 Called 17 [fv x,fv y] (opV none) (divFracCost x y) := by
 have hc:=called_fracDiv x y hy.1
 rw [_root_.Fraction647.over_zero x y h] at hc
 exact hc
theorem whole_good (x:F)(hx:Canonical x):
 Called 19 [fv x] (wholeV x) (wholeCost x) ∧
 Good (wholeRest x).1 ∧ Canonical (wholeRest x).2 ∧
 value (wholeRest x).1 = value x.1/(x.2:Int) ∧
 (0 ≤ value (wholeRest x).2.1 ∧ value (wholeRest x).2.1 < ((wholeRest x).2.2:Int)) ∧
 value (wholeRest x).1 * (x.2:Int) * ((wholeRest x).2.2:Int)
 + value (wholeRest x).2.1 * (x.2:Int) = value x.1 * ((wholeRest x).2.2:Int) := by
 obtain ⟨hq,hr,he⟩:=_root_.Fraction647.wholeRest_spec x hx
 exact ⟨called_wholeRest x,hq,hr,_root_.Fraction647.wholeRest_floor x hx,_root_.Fraction647.wholeRest_range x hx,he⟩
#print axioms make_good
#print axioms make_zero
#print axioms add_good
#print axioms sub_good
#print axioms mul_good
#print axioms div_good
#print axioms div_zero
#print axioms whole_good
end LoomE4.Fraction647
