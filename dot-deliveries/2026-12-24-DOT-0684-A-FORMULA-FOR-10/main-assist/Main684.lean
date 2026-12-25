import PellMainEarly681
namespace LoomE4.PellMain684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellQuote676 LoomE4.PellHelpers681 LoomE4.PellMainEarly681
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000

private theorem zero_add (q:Pair):(⟨0,0⟩:Pair)+q=q:=by apply Pair.ext' <;> simp
private theorem add_zero (q:Pair):q+(⟨0,0⟩:Pair)=q:=by apply Pair.ext' <;> simp
private theorem eqtag1 (k:Nat):close prog 100 (k+1) 7 [.case ⟨"order",3⟩ 1 (.tuple [])]=some (.nat 1,literalQuote.price):=rfl

-- The caller-supplied continuation has not been evaluated by this equation.
theorem main_zero (k d x y mode:Nat)(per:List Value)(hm:mode≤2):
  close prog 100 (k+3) 5 [.tuple (inputFields d x y mode 0 per)]= mainFormula (close prog 100 (k+2)) d x y mode 0 per:=by
  change eval (close prog 100 (k+2)) [.tuple (inputFields d x y mode 0 per)] 100 PellGenerated.body_main= _
  by_cases hmt:mode<2
  · have hme:mode≠2:=by omega
    simp [PellGenerated.body_main,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,truth,mainFormula,inputFields,mainInit,pre,reject,done,cmpL,lenP,getP,natP,lr,li,ca,isp,zero_add,add_zero,Pair.add_assoc',getEvent,lengthEvent,eqtag1,eqtag_exact,eqflag,ord,isnat_exact_nat,hm,hmt,hme,Nat.not_lt_zero]
  · have hme:mode=2:=by omega
    subst mode
    simp [PellGenerated.body_main,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,truth,mainFormula,inputFields,mainInit,pre,reject,done,cmpL,lenP,getP,natP,lr,li,ca,isp,zero_add,add_zero,Pair.add_assoc',getEvent,lengthEvent,eqtag1,eqtag_exact,eqflag,ord,isnat_exact_nat,Nat.not_lt_zero]
#print axioms main_zero
end LoomE4.PellMain684
