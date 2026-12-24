import SOSVecCommon662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem sumEQ_value (n i:Nat)(xs ys es:Exp)(hx:xs.length=n)(hy:ys.length=n)(he:es.length=n)(hi:i≤n):
 program.value 11 [.nat n,xv xs,xv ys,xv es,.nat i]=some (tv (decide (expAdd (xs.drop i) (ys.drop i)=es.drop i))):=by
 induction hh:n-i generalizing i with
 | zero=>
   have he':i=n:=by omega
   subst i
   have h1:xs.drop n=[]:=List.drop_eq_nil_of_le (by omega)
   have h2:ys.drop n=[]:=List.drop_eq_nil_of_le (by omega)
   have h3:es.drop n=[]:=List.drop_eq_nil_of_le (by omega)
   rw [f_sumEQ];simp [sumEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,h1,h2,h3,expAdd]
 | succ k ih=>
   have hlt:i<n:=by omega
   have hin:i≠n:=by omega
   have hx':i<xs.length:=by omega
   have hy':i<ys.length:=by omega
   have he':i<es.length:=by omega
   have hi':i+1≤n:=by omega
   have hk:n-(i+1)=k:=by omega
   have hrec:=ih (i+1) hi' hk
   have hrec':program.value 11 [.nat n,.tuple (xs.map Value.nat),.tuple (ys.map Value.nat),.tuple (es.map Value.nat),.nat (i+1)]=some (tv (decide (expAdd (xs.drop (i+1)) (ys.drop (i+1))=es.drop (i+1)))):=hrec
   have gx:=rawMap Value.nat xs i hx'
   have gy:=rawMap Value.nat ys i hy'
   have ge:=rawMap Value.nat es i he'
   have dx:=List.drop_eq_getElem_cons hx'
   have dy:=List.drop_eq_getElem_cons hy'
   have de:=List.drop_eq_getElem_cons he'
   have hfull : expAdd (xs.drop i) (ys.drop i)=es.drop i ↔
       xs[i]+ys[i]=es[i] ∧ expAdd (xs.drop (i+1)) (ys.drop (i+1))=es.drop (i+1) := by
     rw [dx,dy,de]
     simp only [expAdd,List.cons.injEq]
   simp only [hfull]
   by_cases heq:xs[i]+ys[i]=es[i]
   · have hne:¬xs[i]+ys[i]<es[i]:=by omega
     by_cases hnext:expAdd (xs.drop (i+1)) (ys.drop (i+1))=es.drop (i+1) <;> rw [f_sumEQ] <;> simp [sumEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,xv,getEvent,gx,gy,ge,hlt,hin,heq,hne,hrec',hnext]
   · by_cases hlt':xs[i]+ys[i]<es[i] <;>
     rw [f_sumEQ] <;> simp [sumEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,xv,getEvent,gx,gy,ge,hlt,hin,heq,hlt']

#print axioms sumEQ_value
end LoomE4.SOS662
