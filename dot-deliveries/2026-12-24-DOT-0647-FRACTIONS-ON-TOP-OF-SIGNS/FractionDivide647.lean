import FractionSigned647
namespace LoomE4.FractionSigned647
open FractionGraph647
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
macro "div_price_eq" : tactic => `(tactic| apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,U,Quote.price,localQuote,literalQuote,callQuote,Quote.known,K,cmpP,addP,subP,mulP,divP,fromCost,negCost,flipCost,absCost,diffCost,sumCost,subtractCost,productCost,compareCost,divideCost,tupleP,getEvent,divmodOf,Signed641.fromNat,show bits 0=1 by decide,show bits 1=1 by decide] <;> omega)
theorem divide_body (x:S)(d:Nat):Computes program [enc x,.nat d] body_dividePositive (divideOut x d) (divideCost x d) := by
 cases x with
 | pos n=>
   simp only [body_dividePositive,divideOut,Signed641.dividePositive]
   refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_let (computes_divmod (computes_loc rfl) (computes_loc rfl)) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_tup (obtains_two (computes_call (obtains_one (computes_loc rfl)) rfl rfl (from_body (n/d))) (computes_loc rfl))))))) ?_
   div_price_eq
 | neg n=>
   by_cases h:n%d=0
   · simp only [body_dividePositive,divideOut,Signed641.dividePositive,h,ite_true]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_let (computes_divmod (computes_loc rfl) (computes_loc rfl)) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_caseOf (env':=[.empty,.nat (n%d),.nat (n/d),.tuple [.nat (n/d),.nat (n%d)],.nat n,enc (.neg n),.nat d]) (e':=.tup ⟨"dividePositive","s34"⟩ [.call ⟨"dividePositive","s35"⟩ 1 [.loc ⟨"dividePositive","s36"⟩ 2],.lit ⟨"dividePositive","s37"⟩ (.nat 0)]) (computes_compare (computes_loc rfl) computes_lit) ?_ (computes_tup (obtains_two (computes_call (obtains_one (computes_loc rfl)) rfl rfl (neg_body (n/d))) computes_lit))))))) ?_
     · simp [analyse,orderOf,order,Value.empty,h,findArm,signedChoice,enc,getEvent]
     · simp only [divideCost,h,ite_true];div_price_eq
   · simp only [body_dividePositive,divideOut,Signed641.dividePositive,h,ite_false]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_let (computes_divmod (computes_loc rfl) (computes_loc rfl)) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_let (computes_get (computes_loc rfl) computes_lit) (computes_caseOf (env':=[.nat (n%d),.nat (n/d),.tuple [.nat (n/d),.nat (n%d)],.nat n,enc (.neg n),.nat d]) (e':=.tup ⟨"dividePositive","s38"⟩ [.call ⟨"dividePositive","s39"⟩ 1 [.prim ⟨"dividePositive","s40"⟩ .add (.loc ⟨"dividePositive","s41"⟩ 1) (.lit ⟨"dividePositive","s42"⟩ (.nat 1))],.prim ⟨"dividePositive","s43"⟩ .sub (.loc ⟨"dividePositive","s44"⟩ 5) (.loc ⟨"dividePositive","s45"⟩ 0)]) (computes_compare (computes_loc rfl) computes_lit) ?_ (computes_tup (obtains_two (computes_call (obtains_one (computes_add (computes_loc rfl) computes_lit)) rfl rfl (neg_body (n/d+1))) (computes_sub (computes_loc rfl) (computes_loc rfl))))))))) ?_
     · simp [analyse,orderOf,order,Value.empty,h,findArm,signedChoice,enc,getEvent]
     · simp only [divideCost,h,ite_false];div_price_eq
#print axioms divide_body
end LoomE4.FractionSigned647
