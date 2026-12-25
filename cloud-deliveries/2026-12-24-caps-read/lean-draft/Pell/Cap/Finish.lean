import Shelf4.Pell.Cap.Pair
namespace LoomE4.PellFinish
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open PellGrant LoomE4.PellBody LoomE4.PellShape LoomE4.PellRoute LoomE4.PellQuote LoomE4.PellHelpers LoomE4.PellPair
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000

def litCmp (x y:Nat):Pair:=localQuote.price+literalQuote.price+(compareQuote x y).price
def mc (x y:Nat):Pair:=localQuote.price+localQuote.price+callQuote.price+mp x y
def sx (p:Nat):Nat:=p*p+p*p+1
def sy (p q:Nat):Nat:=p*q+p*q
def sxP (p:Nat):Pair:=mc p p+mc p p+(addQuote (p*p) (p*p)).price+literalQuote.price+(addQuote (p*p+p*p) 1).price
def syP (p q:Nat):Pair:=mc p q+mc p q+(addQuote (p*q) (p*q)).price
def prepend (p:Pair)(r:Value×Pair):Value×Pair:=(r.1,p+r.2)
def pairCall (x y p q mode:Nat)(pp qp:Pair):Value×Pair:=
 prepend (localQuote.price+localQuote.price+pp+qp+localQuote.price+callQuote.price) (pairModel x y p q mode)
def reject:Value×Pair:=(no,doneP)
def alt2:Value:=.case ⟨"pell",3⟩ 2 .empty
def mode2 (x y odd:Nat):Value×Pair:=
 prepend (litCmp odd 0) (if odd=0 then prepend (litCmp x 0) (if x=0 then prepend (litCmp y 0) (if y=0 then (alt2,doneP) else reject) else reject) else reject)
def mode0 (x y p q odd:Nat):Value×Pair:=
 prepend (litCmp 0 0) (prepend (litCmp odd 0) (if odd=0 then pairCall x y p q 0 localQuote.price localQuote.price else pairCall x y (sx p) (sy p q) 0 (sxP p) (syP p q)))
def finishModel (x y p q odd mode:Nat):Value×Pair:=prepend (litCmp mode 2)
 (if mode=2 then mode2 x y odd else prepend (litCmp mode 1)
  (if mode=1 then prepend (litCmp odd 1) (if odd=1 then pairCall x y p q 1 localQuote.price localQuote.price else reject)
   else if mode=0 then mode0 x y p q odd else prepend (litCmp mode 0) reject))
private theorem zero_add (q:Pair): (⟨0,0⟩:Pair)+q=q:=by apply Pair.ext' <;> simp
private theorem add_zero (q:Pair):q+(⟨0,0⟩:Pair)=q:=by apply Pair.ext' <;> simp

theorem finish_exact (k x y p q odd mode:Nat):close prog 100 (k+2) 3 [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat mode]=some (finishModel x y p q odd mode):=by
  change eval (close prog 100 (k+1)) [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat mode] 100 PellGenerated.body_finish=some _
  by_cases hm:mode=0
  · subst mode
    by_cases ho:odd=0
    · subst odd; simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,mode0,prepend,pairCall,litCmp,pair_exact,zero_add,add_zero,Pair.add_assoc']
    · simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,mode0,prepend,pairCall,litCmp,ho,Nat.not_lt_zero,pair_exact,mul_exact,mp,sx,sy,sxP,syP,mc,zero_add,add_zero,Pair.add_assoc']
  · by_cases hm1:mode=1
    · subst mode
      by_cases ho:odd=1
      · subst odd; simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,prepend,pairCall,litCmp,pair_exact,zero_add,add_zero,Pair.add_assoc']
      · by_cases hol:odd<1 <;> simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,prepend,reject,litCmp,doneP,no,truth,ho,hol,zero_add,add_zero,Pair.add_assoc']
    · by_cases hm2:mode=2
      · subst mode
        by_cases ho:odd=0 <;> by_cases hx:x=0 <;> by_cases hy:y=0 <;> simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,mode2,prepend,reject,litCmp,doneP,no,truth,alt2,ho,hx,hy,Nat.not_lt_zero,zero_add,add_zero,Pair.add_assoc']
      · have hlt1:¬mode<1:=by omega
        have hlt2:¬mode<2:=by omega
        simp [PellGenerated.body_finish,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,finishModel,prepend,reject,litCmp,doneP,no,truth,hm,hm1,hm2,hlt1,hlt2,Nat.not_lt_zero,zero_add,add_zero,Pair.add_assoc']
end LoomE4.PellFinish
