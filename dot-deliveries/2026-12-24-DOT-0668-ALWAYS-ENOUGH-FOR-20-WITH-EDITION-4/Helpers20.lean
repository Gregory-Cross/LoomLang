import Ramsey20
import ExactBody20
import Tariff20
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668
set_option maxRecDepth 30000
set_option maxHeartbeats 10000000
def Z : Oracle:=fun _ _=>none
theorem Z_ok : OracleOK program Z:=fun _ _ _ _ h=>by cases h

def eqPrice (a b:Nat):Pair := localQuote.price+localQuote.price+(compareQuote a b).price+literalQuote.price
theorem eq_exact (a b:Nat):
 Call program 0 [.nat a,.nat b] (.nat (if a=b then 1 else 0)) (eqPrice a b) := by
 refine ⟨eqDef,eqBody,rfl,rfl,eval_sound Z_ok _ 256 _ _ _ ?_⟩
 by_cases h:a<b
 · have hne:a≠b:=by omega
   simp [eval,eqBody,primEvent,analyse,findArm,orderOf,order,h,hne,eqPrice]
 · by_cases he:a=b
   · simp [eval,eqBody,primEvent,analyse,findArm,orderOf,order,h,he,eqPrice]
   · simp [eval,eqBody,primEvent,analyse,findArm,orderOf,order,h,he,eqPrice]

theorem lt_exact (a b:Nat):
 Call program 1 [.nat a,.nat b] (.nat (if a<b then 1 else 0)) (eqPrice a b):=by
 refine ⟨ltDef,ltBody,rfl,rfl,eval_sound Z_ok _ 256 _ _ _ ?_⟩
 by_cases h:a<b
 · simp [eval,ltBody,primEvent,analyse,findArm,orderOf,order,h,eqPrice]
 · by_cases he:a=b
   · simp [eval,ltBody,primEvent,analyse,findArm,orderOf,order,h,he,eqPrice]
   · simp [eval,ltBody,primEvent,analyse,findArm,orderOf,order,h,he,eqPrice]

def bitPrice (a i:Nat):Pair :=
 (localQuote.price+localQuote.price+(shrQuote a i).price)+literalQuote.price+(andQuote (a>>>i) 1).price
theorem bit_exact (a i:Nat):
 Call program 2 [.nat a,.nat i] (.nat ((a>>>i)&&&1)) (bitPrice a i):=by
 refine ⟨bitDef,bitBody,rfl,rfl,eval_sound Z_ok _ 256 _ _ _ ?_⟩
 rfl

theorem eq_cap {B a b:Nat}(ha:bits a≤B)(hb:bits b≤B):
 eqPrice a b≤⟨3+(qCmp B).W,(qCmp B).C⟩:=by
 have h:=compare_cap ha hb
 simp [eqPrice,localQuote,literalQuote,Quote.price,Quote.known,qCmp,Pair.le_def] at *
 omega

theorem bit_cap {B n a i:Nat}(hB:1≤B)(ha:bits a≤B)(hi:i≤n):
 bitPrice a i≤⟨3+(qShr B n).W+(qBit B).W,(qShr B n).C+(qBit B).C⟩:=by
 have hs:=shr_cap ha hi
 have hr:bits (a>>>i)≤B:=by rw [shr_width];omega
 have ho:bits 1≤B:=hB
 have ht:=and_cap hr ho
 simp [bitPrice,localQuote,literalQuote,Quote.price,Quote.known,qShr,qBit,Pair.le_def] at *
 omega
#print axioms eq_exact
#print axioms lt_exact
#print axioms bit_exact
#print axioms eq_cap
#print axioms bit_cap
end LoomE4.Ramsey668
