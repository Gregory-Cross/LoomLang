import FractionOption647
import FractionSignedCalls647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S)
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000
/-- All Called theorems describe a transfer boundary, not arbitrary document
admission; exact additional debit excludes caller argument evaluation and fee.
The waiting continuation and trace can be arbitrary. -/
theorem called_gcdNat (a b:Nat):
 Called 10 [.nat a,.nat b] (.nat (Nat.gcd a b)) (gcdCost a b) :=
 called_of_computes rfl rfl (gcd_body a b)
theorem called_normalizeFrac (n:S)(d:Nat)(hd:0<d):
 Called 11 [enc n,.nat d] (fv (_root_.Fraction647.normalize n d)) (normCost n d) ∧
 _root_.Fraction647.Canonical (_root_.Fraction647.normalize n d) ∧
 _root_.Fraction647.Cross (_root_.Fraction647.normalize n d) (n,d) :=
 ⟨called_of_computes rfl rfl (norm_body n d),
  _root_.Fraction647.normalize_canonical n d hd,
  _root_.Fraction647.normalize_cross n d hd⟩
theorem called_fromTwo (n d:S)(hd:Signed641.Good d):
 Called 12 [enc n,enc d] (opV (_root_.Fraction647.ofTwo n d)) (makeCost n d) :=
 called_of_computes rfl rfl (make_body n d hd)
theorem called_rawAddFrac (x y:F):
 Called 13 [fv x,fv y] (fenc (rawN x y) (x.2*y.2)) (rawCost x y) :=
 called_of_computes rfl rfl (raw_add_body x y)
theorem called_fracAdd (x y:F):
 Called 14 [fv x,fv y] (fv (_root_.Fraction647.plus x y)) (addFracCost x y) :=
 called_of_computes rfl rfl (frac_add_body x y)
theorem called_fracSub (x y:F):
 Called 15 [fv x,fv y] (fv (_root_.Fraction647.minus x y)) (subFracCost x y) :=
 called_of_computes rfl rfl (frac_sub_body x y)
theorem called_fracMul (x y:F):
 Called 16 [fv x,fv y] (fv (_root_.Fraction647.times x y)) (mulFracCost x y) :=
 called_of_computes rfl rfl (frac_mul_body x y)
theorem called_fracDiv (x y:F)(hy:Signed641.Good y.1):
 Called 17 [fv x,fv y] (opV (_root_.Fraction647.over x y)) (divFracCost x y) :=
 called_of_computes rfl rfl (frac_div_body x y hy)
theorem called_fracCmp (x y:F):
 Called 18 [fv x,fv y] (.case order (_root_.Fraction647.compareFrac x y) .empty) (cmpFracCost x y) ∧
 _root_.Fraction647.compareFrac x y = Signed641.orderInt (Signed641.value x.1*(y.2:Int)) (Signed641.value y.1*(x.2:Int)) :=
 ⟨called_of_computes rfl rfl (frac_cmp_body x y), _root_.Fraction647.compare_spec x y⟩
theorem called_wholeRest (x:F):
 Called 19 [fv x] (wholeV x) (wholeCost x) :=
 called_of_computes rfl rfl (frac_whole_body x)
#print axioms called_gcdNat
#print axioms called_normalizeFrac
#print axioms called_fromTwo
#print axioms called_rawAddFrac
#print axioms called_fracAdd
#print axioms called_fracSub
#print axioms called_fracMul
#print axioms called_fracDiv
#print axioms called_fracCmp
#print axioms called_wholeRest
end LoomE4.Fraction647
