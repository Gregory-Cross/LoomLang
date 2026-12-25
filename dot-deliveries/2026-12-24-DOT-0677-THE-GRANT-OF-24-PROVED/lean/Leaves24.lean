import Program24
import ExactBody20
import Tariff24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def sV (s:Bool)(v:Nat):Value:=.case ⟨"signed",2⟩ (if s then 1 else 0) (.nat v)
def rV (r:Nat):Value:=.case ⟨"relation",3⟩ r (.tuple [])
def truthV (b:Bool):Value:=.case ⟨"truth",2⟩ (if b then 1 else 0) (.tuple [])
def pairV (p q:Nat):Value:=.tuple [.nat p,.nat q]
def NoCalls : Oracle:=fun _ _=>none
theorem noCalls_ok:OracleOK program NoCalls:=fun _ _ _ _ h=>by cases h
noncomputable def extendO (o:Oracle)(f:Nat)(vs:List Value)(v:Value)(p:Pair):Oracle:=by
 classical
 exact
 fun g ws => if g=f ∧ ws=vs then some (v,p) else o g ws
theorem extendO_ok {o:Oracle}{f:Nat}{vs:List Value}{v:Value}{p:Pair}(ho:OracleOK program o)(hc:Call program f vs v p):
 OracleOK program (extendO o f vs v p):=by
 intro g ws x q h
 unfold extendO at h
 split at h
 · next he=>obtain ⟨rfl,rfl⟩:=he;cases h;exact hc
 · exact ho _ _ _ _ h
theorem extendO_hit (o:Oracle)(f:Nat)(vs:List Value)(v:Value)(p:Pair):
 extendO o f vs v p f vs=some (v,p):=by simp [extendO]
theorem extendO_miss {o:Oracle}{f g:Nat}{vs ws:List Value}{v:Value}{p:Pair}(h:g≠f):
 extendO o f vs v p g ws=o g ws:=by simp [extendO,h]

@[simp] theorem pair0L (p:Pair): (⟨0,0⟩:Pair)+p=p := Pair.ext' (Nat.zero_add _) (Nat.zero_add _)
@[simp] theorem pair0R (p:Pair): p+⟨0,0⟩=p := Pair.ext' (Nat.add_zero _) (Nat.add_zero _)
def minusOut (s:Bool)(x d:Nat):Value := if s then pairV (x*d) 0 else pairV 0 (x*d)
def minusPrice (s:Bool)(x d:Nat):Pair:=
 localQuote.price + (if s then localQuote.price+localQuote.price+(mulQuote x d).price+literalQuote.price+(tupleQuote [.nat (x*d),.nat 0]).price else literalQuote.price+(localQuote.price+localQuote.price+(mulQuote x d).price)+(tupleQuote [.nat 0,.nat (x*d)]).price)

theorem minus_exact (s:Bool)(x d:Nat):
 Call program 0 [sV s x,.nat d] (minusOut s x d) (minusPrice s x d):=by
 refine ⟨minusDef,minusBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 cases s <;> simp [eval,args,analyse,findArm,minusBody,sV,minusOut,pairV,minusPrice,primEvent,Pair.add_assoc']

theorem minus_budget (s:Bool)(x d H b:Nat)(hx:bits x≤b)(hd:bits d≤b)(hH:3≤H)(hbH:2*b≤H):
 (minusPrice s x d)≤minusBill H b:=by
 have h:=mul_cap hx hd
 have hxy:bits (x*d)≤H:=by
  have h0 : bits (x*d)≤bits x+bits d:=(lt_two_pow_iff_bits_le (by have := bits_pos x;omega)).1 lt_two_pow_mul
  omega
 have h0:bits 0≤H:=by have := bits_pos 0; exact Nat.le_trans (by decide:bits 0≤3) hH
 have hT0:=tuple2_cap (x:=.nat 0) (y:=.nat (x*d)) h0 hxy
 have hT1:=tuple2_cap (x:=.nat (x*d)) (y:=.nat 0) hxy h0
 cases s <;> simp [Pair.le_def,minusPrice,minusBill,bill,localQuote,literalQuote,Quote.price,Quote.known,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

def fitsOut (r a b:Nat):Value:=truthV (if r=0 then decide (a≤b) else if r=1 then decide (a<b) else decide (a=b))
def fitsPrice (a b:Nat):Pair:=localQuote.price+ (localQuote.price+localQuote.price+(compareQuote a b).price+literalQuote.price)
theorem fits_exact (r a b:Nat)(hr:r<3):
 Call program 3 [rV r,.nat a,.nat b] (fitsOut r a b) (fitsPrice a b):=by
 refine ⟨fitsDef,fitsBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 have hrel:r=0∨r=1∨r=2:=by omega
 rcases hrel with rfl|rfl|rfl <;>
   by_cases hl:a<b <;> by_cases he:a=b <;> simp [eval,args,fitsBody,rV,fitsOut,truthV,fitsPrice,primEvent,analyse,findArm,orderOf,order,hl,he,Pair.add_assoc'] <;> omega
theorem fits_budget (a b H t:Nat)(ha:bits a≤H)(hb:bits b≤H):
 fitsPrice a b≤fitsBill H t:=by
 have h:=cmp_cap ha hb
 simp [Pair.le_def,fitsPrice,fitsBill,bill,localQuote,literalQuote,Quote.price,Quote.known,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *
 omega
#print axioms minus_exact
#print axioms minus_budget
#print axioms fits_exact
#print axioms fits_budget
end LoomE4.Inequalities
