import FractionCalls647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S value Good abs)
open _root_.Fraction647 (Canonical plus minus times over ofTwo wholeRest)
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000

theorem fromTwo_zero_sound (n d:S)(hd:Good d)(hz:value d=0):
 Called 12 [enc n,enc d] (opV none) (makeCost n d) := by
 rw [←_root_.Fraction647.ofTwo_zero_value n d hz]
 exact called_fromTwo n d hd

theorem fromTwo_sound (n d:S)(hd:Good d)(hn:0<abs d):
 ∃ f:F, Called 12 [enc n,enc d] (opV (some f)) (makeCost n d) ∧ Canonical f ∧
 value f.1 * value d = value n*(f.2:Int) := by
 obtain ⟨f,hf,hcan,hcross⟩:=_root_.Fraction647.ofTwo_nonzero n d hn
 exact ⟨f,by rw [←hf];exact called_fromTwo n d hd,hcan,hcross⟩

theorem fracAdd_sound (x y:F)(hx:Canonical x)(hy:Canonical y):
 ∃ f:F, Called 14 [fv x,fv y] (fv f) (addFracCost x y) ∧ Canonical f ∧
 value f.1 * ((x.2*y.2:Nat):Int) = (value x.1*(y.2:Int)+value y.1*(x.2:Int))*(f.2:Int) :=
 ⟨plus x y,called_fracAdd x y,_root_.Fraction647.plus_spec x y hx hy⟩

theorem fracSub_sound (x y:F)(hx:Canonical x)(hy:Canonical y):
 ∃ f:F, Called 15 [fv x,fv y] (fv f) (subFracCost x y) ∧ Canonical f ∧
 value f.1 * ((x.2*y.2:Nat):Int) = (value x.1*(y.2:Int)-value y.1*(x.2:Int))*(f.2:Int) :=
 ⟨minus x y,called_fracSub x y,_root_.Fraction647.minus_spec x y hx hy⟩

theorem fracMul_sound (x y:F)(hx:Canonical x)(hy:Canonical y):
 ∃ f:F, Called 16 [fv x,fv y] (fv f) (mulFracCost x y) ∧ Canonical f ∧
 value f.1 * ((x.2*y.2:Nat):Int) = (value x.1*value y.1)*(f.2:Int) :=
 ⟨times x y,called_fracMul x y,_root_.Fraction647.times_spec x y hx hy⟩

theorem fracDiv_zero_sound (x y:F)(hy:Canonical y)(hz:value y.1=0):
 Called 17 [fv x,fv y] (opV none) (divFracCost x y) := by
 rw [←_root_.Fraction647.over_zero_value x y hz]
 exact called_fracDiv x y hy.1

theorem fracDiv_sound (x y:F)(hx:Canonical x)(hy:Canonical y)(hn:0<abs y.1):
 ∃ f:F, Called 17 [fv x,fv y] (opV (some f)) (divFracCost x y) ∧ Canonical f ∧
 value f.1 * ((x.2:Int)*value y.1) = (value x.1*(y.2:Int))*(f.2:Int) := by
 obtain ⟨f,hf,hcan,hcross⟩:=_root_.Fraction647.over_spec x y hx hy hn
 exact ⟨f,by rw [←hf];exact called_fracDiv x y hy.1,hcan,hcross⟩

theorem fracCmp_sound (x y:F):
 Called 18 [fv x,fv y] (.case order (Signed641.orderInt (value x.1*(y.2:Int)) (value y.1*(x.2:Int))) .empty) (cmpFracCost x y) := by
 rw [←_root_.Fraction647.compare_spec x y]
 exact (called_fracCmp x y).1

theorem wholeRest_sound (x:F)(hx:Canonical x):
 ∃ (q:S)(f:F), Called 19 [fv x] (.tuple [enc q,fv f]) (wholeCost x) ∧
 Good q ∧ Canonical f ∧
 value q * (x.2:Int) * (f.2:Int)+value f.1*(x.2:Int)=value x.1*(f.2:Int) ∧
 0≤value f.1 ∧ value f.1<(f.2:Int) ∧ value q=value x.1/(x.2:Int) := by
 obtain ⟨hg,hc,he⟩:=_root_.Fraction647.wholeRest_spec x hx
 obtain ⟨h0,h1⟩:=_root_.Fraction647.wholeRest_range x hx
 exact ⟨(wholeRest x).1,(wholeRest x).2,called_wholeRest x,hg,hc,he,h0,h1,_root_.Fraction647.wholeRest_floor x hx⟩

#print axioms fromTwo_zero_sound
#print axioms fromTwo_sound
#print axioms fracAdd_sound
#print axioms fracSub_sound
#print axioms fracMul_sound
#print axioms fracDiv_zero_sound
#print axioms fracDiv_sound
#print axioms fracCmp_sound
#print axioms wholeRest_sound
end LoomE4.Fraction647
