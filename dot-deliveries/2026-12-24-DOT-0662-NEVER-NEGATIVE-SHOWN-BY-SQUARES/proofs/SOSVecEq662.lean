import SOSVecCommon662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem vecEQ_value (n i:Nat)(xs ys:Exp)(hx:xs.length=n)(hy:ys.length=n)(hi:i≤n):
 program.value 2 [.nat n,xv xs,xv ys,.nat i]=some (tv (decide (xs.drop i=ys.drop i))):=by
 induction hh:n-i generalizing i with
 | zero=>
   have he:i=n:=by omega
   subst i
   have h1:xs.drop n=[]:=List.drop_eq_nil_of_le (by omega)
   have h2:ys.drop n=[]:=List.drop_eq_nil_of_le (by omega)
   rw [f_vecEQ];simp [vecEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,h1,h2]
 | succ k ih=>
   have hlt:i<n:=by omega
   have hin:i≠n:=by omega
   have hx':i<xs.length:=by omega
   have hy':i<ys.length:=by omega
   have hi':i+1≤n:=by omega
   have hk:n-(i+1)=k:=by omega
   have hrec:=ih (i+1) hi' hk
   have hrec':program.value 2 [.nat n,.tuple (xs.map Value.nat),.tuple (ys.map Value.nat),.nat (i+1)]=some (tv (decide (xs.drop (i+1)=ys.drop (i+1)))):=hrec
   have gx:=rawMap Value.nat xs i hx'
   have gy:=rawMap Value.nat ys i hy'
   have dx:=List.drop_eq_getElem_cons hx'
   have dy:=List.drop_eq_getElem_cons hy'
   by_cases he:xs[i]=ys[i]
   · have hne:¬xs[i]<ys[i]:=by omega
     by_cases hnext:xs.drop (i+1)=ys.drop (i+1)
     · have hfull:xs.drop i=ys.drop i:=by rw [dx,dy,he,hnext]
       rw [f_vecEQ];simp [vecEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,xv,getEvent,gx,gy,hlt,hin,he,hne,hrec',hnext,hfull]
     · have hfull:xs.drop i≠ys.drop i:=by intro hh;rw [dx,dy] at hh;exact hnext (List.cons.inj hh).2
       rw [f_vecEQ];simp [vecEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,xv,getEvent,gx,gy,hlt,hin,he,hne,hrec',hnext,hfull]
   · have hfull:xs.drop i≠ys.drop i:=by intro hh;rw [dx,dy] at hh;exact he (List.cons.inj hh).1
     by_cases hlt':xs[i]<ys[i] <;>
     rw [f_vecEQ] <;> simp [vecEQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,xv,getEvent,gx,gy,hlt,hin,he,hlt',hfull]
#print axioms vecEQ_value
end LoomE4.SOS662
