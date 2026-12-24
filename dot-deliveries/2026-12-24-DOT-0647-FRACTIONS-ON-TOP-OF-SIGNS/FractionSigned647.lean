import FractionGraph647
import SignedMath
namespace LoomE4.FractionSigned647
open FractionGraph647
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000

def signedChoice : Choice := ⟨"signed",2⟩
def enc : S → Value
 | .pos n => .case signedChoice 0 (.nat n)
 | .neg n => .case signedChoice 1 (.nat n)
def U (n:Nat):Pair := ⟨n,0⟩
def K (n:Nat):Pair := (caseQuote (.nat n)).price
def cmpP (a b:Nat):Pair := (compareQuote a b).price
def addP (a b:Nat):Pair := (addQuote a b).price
def subP (a b:Nat):Pair := (subQuote a b).price
def mulP (a b:Nat):Pair := (mulQuote a b).price
def divP (a b:Nat):Pair := (divmodQuote a b).price
def fromCost (n:Nat):Pair := U 1+K n
def negCost (n:Nat):Pair := U 3+cmpP n 0+K n
def flipCost : S→Pair
 | .pos n=>U 3+negCost n
 | .neg n=>U 3+fromCost n
def absCost : Pair := U 2
def diffCost (a b:Nat):Pair := U 5+cmpP a b+(if a<b then subP b a+negCost (b-a) else subP a b+fromCost (a-b))
def sumCost : S→S→Pair
 | .pos a,.pos b=>U 5+addP a b+fromCost (a+b)
 | .pos a,.neg b=>U 5+diffCost a b
 | .neg a,.pos b=>U 5+diffCost b a
 | .neg a,.neg b=>U 5+addP a b+negCost (a+b)
def subtractCost (a b:S):Pair:=U 4+flipCost b+sumCost a (Signed641.negate b)
def productCost : S→S→Pair
 | .pos a,.pos b=>U 5+mulP a b+fromCost (a*b)
 | .pos a,.neg b=>U 5+mulP a b+negCost (a*b)
 | .neg a,.pos b=>U 5+mulP a b+negCost (a*b)
 | .neg a,.neg b=>U 5+mulP a b+fromCost (a*b)
def compareCost : S→S→Pair
 | .pos a,.pos b=>U 4+cmpP a b
 | .neg a,.neg b=>U 4+cmpP b a
 | _,_=>U 3
def divideOut (a:S)(d:Nat):Value:=let x:=Signed641.dividePositive a d; .tuple [enc x.1,.nat x.2]
def tupleP (a:S)(n:Nat):Pair:=(tupleQuote [enc a,.nat n]).price
def divideCost : S→Nat→Pair
 | .pos n,d=>let q:=n/d;let r:=n%d;U 16+divP n d+fromCost q+tupleP (.pos q) r
 | .neg n,d=>let q:=n/d;let r:=n%d;
    if r=0 then U 18+divP n d+cmpP r 0+negCost q+tupleP (Signed641.negative q) 0
    else U 20+divP n d+cmpP r 0+addP q 1+subP d r+negCost (q+1)+tupleP (Signed641.negative (q+1)) (d-r)

-- helper for exact sum rearrangements; unfold only fixed tolls/Pair, not numeric tariff.
macro "price_eq" : tactic => `(tactic| apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,U,Quote.price,localQuote,literalQuote,callQuote,Quote.known,K,cmpP,addP,subP,mulP,divP,fromCost,negCost,flipCost,absCost,diffCost,sumCost,subtractCost,productCost,compareCost,divideCost,tupleP] <;> omega)

theorem from_body (n:Nat) : Computes program [.nat n] body_fromNat (enc (Signed641.fromNat n)) (fromCost n) := by
 unfold body_fromNat Signed641.fromNat enc
 refine Computes.cast (computes_cas (computes_loc rfl)) ?_
 price_eq

theorem neg_body (n:Nat) : Computes program [.nat n] body_negative (enc (Signed641.negative n)) (negCost n) := by
 unfold body_negative Signed641.negative
 by_cases h:n=0
 · subst n
   simp only [ite_true]
   refine Computes.cast (computes_caseOf (env':=[.empty,.nat 0]) (e':=.cas ⟨"negative","s4"⟩ signedChoice 0 (.lit ⟨"negative","s5"⟩ (.nat 0))) (computes_compare (computes_loc rfl) computes_lit) ?_ (computes_cas computes_lit)) ?_
   · rfl
   · price_eq
 · simp only [h,ite_false]
   refine Computes.cast (computes_caseOf (env':=[.nat n]) (e':=.cas ⟨"negative","s6"⟩ signedChoice 1 (.loc ⟨"negative","s7"⟩ 0)) (computes_compare (computes_loc rfl) computes_lit) ?_ (computes_cas (computes_loc rfl))) ?_
   · simp [analyse,orderOf,order,Value.empty,h,findArm,signedChoice,show ¬ n<0 by omega]
   · price_eq

theorem abs_body (a:S):Computes program [enc a] body_abs (.nat (Signed641.abs a)) absCost := by
 cases a <;> simp only [Signed641.abs,body_abs,enc]
 all_goals refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_loc rfl)) ?_
 all_goals price_eq

theorem negate_body (a:S):Computes program [enc a] body_negate (enc (Signed641.negate a)) (flipCost a) := by
 cases a with
 | pos n=>
   simp only [Signed641.negate,body_negate,enc]
   refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_loc rfl)) rfl rfl (neg_body n))) ?_
   price_eq
 | neg n=>
   simp only [Signed641.negate,body_negate,enc]
   refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_loc rfl)) rfl rfl (from_body n))) ?_
   price_eq

theorem diff_body (a b:Nat):Computes program [.nat a,.nat b] body_difference (enc (Signed641.difference a b)) (diffCost a b) := by
 unfold body_difference Signed641.difference
 by_cases h:a<b
 · simp only [h,ite_true]
   refine Computes.cast (computes_caseOf (env':=[.empty,.nat a,.nat b]) (e':=.call ⟨"difference","s4"⟩ 1 [.prim ⟨"difference","s5"⟩ .sub (.loc ⟨"difference","s6"⟩ 2) (.loc ⟨"difference","s7"⟩ 1)]) (computes_compare (computes_loc rfl) (computes_loc rfl)) ?_ (computes_call (obtains_one (computes_sub (computes_loc rfl) (computes_loc rfl))) rfl rfl (neg_body (b-a)))) ?_
   · simp [analyse,orderOf,order,Value.empty,h,findArm]
   · simp only [diffCost,h,ite_true];price_eq
 · simp only [h,ite_false]
   refine Computes.cast (computes_caseOf (env':=[.nat a,.nat b]) (e':=.call ⟨"difference","s8"⟩ 0 [.prim ⟨"difference","s9"⟩ .sub (.loc ⟨"difference","s10"⟩ 0) (.loc ⟨"difference","s11"⟩ 1)]) (computes_compare (computes_loc rfl) (computes_loc rfl)) ?_ (computes_call (obtains_one (computes_sub (computes_loc rfl) (computes_loc rfl))) rfl rfl (from_body (a-b)))) ?_
   · by_cases he:a=b <;> simp [analyse,orderOf,order,Value.empty,h,he,findArm]
   · simp only [diffCost,h,ite_false];price_eq

theorem add_body (x y:S):Computes program [enc x,enc y] body_add (enc (Signed641.add x y)) (sumCost x y) := by
 cases x with
 | pos a=>
   cases y with
   | pos b=>
     simp only [Signed641.add,body_add,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_add (computes_loc rfl) (computes_loc rfl))) rfl rfl (from_body (a+b))))) ?_
     price_eq
   | neg b=>
     simp only [Signed641.add,body_add,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (diff_body a b)))) ?_
     price_eq
 | neg a=>
   cases y with
   | pos b=>
     simp only [Signed641.add,body_add,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (diff_body b a)))) ?_
     price_eq
   | neg b=>
     simp only [Signed641.add,body_add,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_add (computes_loc rfl) (computes_loc rfl))) rfl rfl (neg_body (a+b))))) ?_
     price_eq

theorem subtract_body (x y:S):Computes program [enc x,enc y] body_subtract (enc (Signed641.subtract x y)) (subtractCost x y) := by
 unfold Signed641.subtract body_subtract
 refine Computes.cast (computes_call (obtains_two (computes_loc rfl) (computes_call (obtains_one (computes_loc rfl)) rfl rfl (negate_body y))) rfl rfl (add_body x (Signed641.negate y))) ?_
 price_eq

theorem multiply_body (x y:S):Computes program [enc x,enc y] body_multiply (enc (Signed641.multiply x y)) (productCost x y) := by
 cases x with
 | pos a=>
   cases y with
   | pos b=>
     simp only [Signed641.multiply,body_multiply,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_mul (computes_loc rfl) (computes_loc rfl))) rfl rfl (from_body (a*b))))) ?_
     price_eq
   | neg b=>
     simp only [Signed641.multiply,body_multiply,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_mul (computes_loc rfl) (computes_loc rfl))) rfl rfl (neg_body (a*b))))) ?_
     price_eq
 | neg a=>
   cases y with
   | pos b=>
     simp only [Signed641.multiply,body_multiply,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_mul (computes_loc rfl) (computes_loc rfl))) rfl rfl (neg_body (a*b))))) ?_
     price_eq
   | neg b=>
     simp only [Signed641.multiply,body_multiply,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_call (obtains_one (computes_mul (computes_loc rfl) (computes_loc rfl))) rfl rfl (from_body (a*b))))) ?_
     price_eq

theorem compare_body (x y:S):Computes program [enc x,enc y] body_compare (.case order (Signed641.compare x y) .empty) (compareCost x y) := by
 cases x with
 | pos a=>
   cases y with
   | pos b=>
     simp only [Signed641.compare,body_compare,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_compare (computes_loc rfl) (computes_loc rfl)))) ?_
     price_eq
   | neg b=>
     simp only [Signed641.compare,body_compare,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl computes_lit)) ?_
     price_eq
 | neg a=>
   cases y with
   | pos b=>
     simp only [Signed641.compare,body_compare,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl computes_lit)) ?_
     price_eq
   | neg b=>
     simp only [Signed641.compare,body_compare,enc]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_loc rfl) rfl (computes_compare (computes_loc rfl) (computes_loc rfl)))) ?_
     price_eq

#print axioms from_body
#print axioms neg_body
#print axioms abs_body
#print axioms negate_body
#print axioms diff_body
#print axioms add_body
#print axioms subtract_body
#print axioms multiply_body
#print axioms compare_body
end LoomE4.FractionSigned647
