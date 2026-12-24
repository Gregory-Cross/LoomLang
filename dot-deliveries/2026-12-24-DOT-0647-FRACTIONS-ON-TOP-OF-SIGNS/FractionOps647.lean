import FractionCore647
import FractionMath647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S)
abbrev F := _root_.Fraction647.Fraction
def fv (f:F):Value:=fenc f.1 f.2
def opV : Option F→Value
 | none=>.case ⟨"option",2⟩ 0 .empty
 | some f=>.case ⟨"option",2⟩ 1 (fv f)
def xf (n:S)(d:Nat):S:=Signed641.multiply n (Signed641.fromNat d)
def cp (n:S)(d:Nat):Pair:=U 12+fromCost d+productCost n (Signed641.fromNat d)
def rawN (x y:F):S:=Signed641.add (xf x.1 y.2) (xf y.1 x.2)
def rawSubN (x y:F):S:=Signed641.subtract (xf x.1 y.2) (xf y.1 x.2)
def rawCost (x y:F):Pair:=cp x.1 y.2+cp y.1 x.2+U 11+sumCost (xf x.1 y.2) (xf y.1 x.2)+mulP x.2 y.2+(tupleQuote [enc (rawN x y),.nat (x.2*y.2)]).price
def rawSubCost (x y:F):Pair:=cp x.1 y.2+cp y.1 x.2+U 11+subtractCost (xf x.1 y.2) (xf y.1 x.2)+mulP x.2 y.2+(tupleQuote [enc (rawSubN x y),.nat (x.2*y.2)]).price
def addFracCost (x y:F):Pair:=U 14+rawCost x y+normCost (rawN x y) (x.2*y.2)
def subFracCost (x y:F):Pair:=U 11+rawSubCost x y+normCost (rawSubN x y) (x.2*y.2)
def mulFracCost (x y:F):Pair:=U 22+productCost x.1 y.1+mulP x.2 y.2+normCost (Signed641.multiply x.1 y.1) (x.2*y.2)
def cmpFracCost (x y:F):Pair:=cp x.1 y.2+cp y.1 x.2+U 1+compareCost (xf x.1 y.2) (xf y.1 x.2)
def wrapCost (n:S)(d:Nat):Pair:=(caseQuote (normV n d)).price
def makeCost (n d:S):Pair:=match d with
 | .pos a=>if a=0 then U 4+cmpP a 0 else U 6+cmpP a 0+normCost n a+wrapCost n a
 | .neg a=>U 5+flipCost n+normCost (Signed641.negate n) a+wrapCost (Signed641.negate n) a
def divFracCost (x y:F):Pair:=
 let n:=xf x.1 y.2
 match y.1 with
 | .pos a=>if a=0 then cp x.1 y.2+U 8+cmpP a 0
     else cp x.1 y.2+U 15+cmpP a 0+mulP x.2 a+normCost n (x.2*a)+wrapCost n (x.2*a)
 | .neg a=>cp x.1 y.2+U 14+flipCost n+mulP x.2 a+normCost (Signed641.negate n) (x.2*a)+wrapCost (Signed641.negate n) (x.2*a)
def wholeV (x:F):Value:=let r:=_root_.Fraction647.wholeRest x;.tuple [enc r.1,fv r.2]
def wholeCost (x:F):Pair:=
 let qr:=Signed641.dividePositive x.1 x.2
 U 28+divideCost x.1 x.2+fromCost qr.2+normCost (Signed641.fromNat qr.2) x.2+(tupleQuote [enc qr.1,normV (Signed641.fromNat qr.2) x.2]).price

set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
macro "ops_price" : tactic => `(tactic| apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,U,Quote.price,localQuote,literalQuote,callQuote,Quote.known,K,cmpP,addP,subP,mulP,divP,getEvent,divmodOf,show bits 0=1 by decide,show bits 1=1 by decide,cp,rawCost,rawSubCost,addFracCost,subFracCost,mulFracCost,cmpFracCost,makeCost,divFracCost,wrapCost,wholeCost,xf,rawN,rawSubN,fv,fenc,normV,normNum,normDen,_root_.Fraction647.normalize] <;> omega)

-- Explicit local-field computation for an already formed tuple.
theorem getLoc {env:List Value}{s a b:Site}{j i:Nat}{vs:List Value}{v:Value}
 (h:env[j]?=some (.tuple vs))(hi:vs[i]?=some v):
 Computes program env (.get s (.loc a j) (.lit b (.nat i))) v (U (4+bits i)) := by
 refine Computes.cast (computes_get_inside (computes_loc h) computes_lit hi) ?_
 apply Pair.ext' <;> simp [U,Quote.price,Quote.known,localQuote,literalQuote,Pair.add_W,Pair.add_C] <;> omega
macro "getfield" : term => `(getLoc rfl rfl)

-- Common cross-product expression: use exact signed-body proofs rechecked on the extended graph.
macro "product_get" : term => `(computes_call
 (obtains_two getfield
   (computes_call (obtains_one getfield) rfl rfl (from_body _)))
 rfl rfl (multiply_body _ _))
theorem raw_add_body (x y:F):
 Computes program [fv x,fv y] body_rawAddFrac (fenc (rawN x y) (x.2*y.2)) (rawCost x y) := by
 unfold body_rawAddFrac rawN xf
 refine Computes.cast (computes_tup (obtains_two
    (computes_call (obtains_two product_get product_get) rfl rfl (add_body _ _))
    (computes_mul getfield getfield))) ?_
 ops_price

theorem frac_add_body (x y:F):
 Computes program [fv x,fv y] body_fracAdd (fv (_root_.Fraction647.plus x y)) (addFracCost x y) := by
 unfold body_fracAdd _root_.Fraction647.plus
 change Computes program [fv x,fv y] _ (normV (rawN x y) (x.2*y.2)) _
 refine Computes.cast (computes_let (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (raw_add_body x y))
    (computes_call (obtains_two getfield getfield) rfl rfl (norm_body (rawN x y) (x.2*y.2)))) ?_
 ops_price

theorem frac_sub_body (x y:F):
 Computes program [fv x,fv y] body_fracSub (fv (_root_.Fraction647.minus x y)) (subFracCost x y) := by
 unfold body_fracSub _root_.Fraction647.minus
 change Computes program [fv x,fv y] _ (normV (rawSubN x y) (x.2*y.2)) _
 refine Computes.cast (computes_let
    (computes_tup (obtains_two (computes_call (obtains_two product_get product_get) rfl rfl (subtract_body _ _))
     (computes_mul getfield getfield)))
    (computes_call (obtains_two getfield getfield) rfl rfl (norm_body (rawSubN x y) (x.2*y.2)))) ?_
 ops_price

theorem frac_mul_body (x y:F):
 Computes program [fv x,fv y] body_fracMul (fv (_root_.Fraction647.times x y)) (mulFracCost x y) := by
 unfold body_fracMul _root_.Fraction647.times
 change Computes program [fv x,fv y] _ (normV (Signed641.multiply x.1 y.1) (x.2*y.2)) _
 refine Computes.cast (computes_call (obtains_two
    (computes_call (obtains_two getfield getfield) rfl rfl (multiply_body _ _))
    (computes_mul getfield getfield))
    rfl rfl (norm_body (Signed641.multiply x.1 y.1) (x.2*y.2))) ?_
 ops_price

theorem frac_cmp_body (x y:F):
 Computes program [fv x,fv y] body_fracCmp (.case order (_root_.Fraction647.compareFrac x y) .empty) (cmpFracCost x y) := by
 unfold body_fracCmp _root_.Fraction647.compareFrac
 refine Computes.cast (computes_call (obtains_two product_get product_get) rfl rfl (compare_body _ _)) ?_
 ops_price

theorem frac_whole_body (x:F):
 Computes program [fv x] body_wholeRest (wholeV x) (wholeCost x) := by
 unfold body_wholeRest wholeV _root_.Fraction647.wholeRest
 refine Computes.cast (computes_let
   (computes_call (obtains_two getfield getfield) rfl rfl (divide_body x.1 x.2))
   (computes_tup (obtains_two getfield
      (computes_call (obtains_two (computes_call (obtains_one getfield) rfl rfl (from_body (Signed641.dividePositive x.1 x.2).2))
         getfield) rfl rfl (norm_body (Signed641.fromNat (Signed641.dividePositive x.1 x.2).2) x.2))))) ?_
 ops_price

#print axioms raw_add_body
#print axioms frac_add_body
#print axioms frac_sub_body
#print axioms frac_mul_body
#print axioms frac_cmp_body
#print axioms frac_whole_body
end LoomE4.Fraction647
