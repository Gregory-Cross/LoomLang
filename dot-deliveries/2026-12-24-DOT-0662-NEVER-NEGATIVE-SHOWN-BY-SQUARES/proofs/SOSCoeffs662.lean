import SOSVectors662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem coeffP_value (n i:Nat)(p:Poly)(e:Exp)(hp:allShape n p)(he:e.length=n)(hi:i≤p.length):
 program.value 18 [.nat n,polyV p,xv e,.nat i]=some (pv (coeffFirst (p.drop i) e)):=by
 induction hh:p.length-i generalizing i with
 | zero=>
   have hEq:i=p.length:=by omega
   subst i
   rw [f_coeffP];simp [coeffPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,lengthEvent,coeffFirst,pv,zeroP]
 | succ k ih=>
   have hl:i<p.length:=by omega
   have hne:i≠p.length:=by omega
   let a:=p[i]
   have hmem:a∈p:=List.getElem_mem hl
   have ha:=hp a hmem
   have hget:=rawMap termV p i hl
   have hdrop:=List.drop_eq_getElem_cons hl
   have hre:=ih (i+1) (by omega) (by omega)
   have heq:=vecEQ_value n 0 a.1 e ha he (by omega)
   have heq':program.value 2 [.nat n,.tuple (a.1.map Value.nat),.tuple (e.map Value.nat),.nat 0]=some (tv (decide (a.1=e))):=by simpa [xv] using heq
   have hstep:coeffFirst (p.drop i) e=if a.1=e then a.2 else coeffFirst (p.drop (i+1)) e:=by rw [hdrop];rfl
   rw [hstep]
   by_cases h:a.1=e
   · have hself:program.value 2 [.nat n,.tuple (e.map Value.nat),.tuple (e.map Value.nat),.nat 0]=some yes:=by simpa [xv,yes] using vecEQ_value n 0 e e he he (by omega)
     rw [f_coeffP];simp [coeffPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,termV,pv,getEvent,lengthEvent,hget,hl,hne,heq',hself,a,h,yes]
   · have hre':program.value 18 [.nat n,.tuple (p.map termV),.tuple (e.map Value.nat),.nat (i+1)]=some (pv (coeffFirst (p.drop (i+1)) e)):=hre
     rw [f_coeffP];simp [coeffPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,termV,pv,getEvent,lengthEvent,hget,hl,hne,heq',a,h,hre']

def qTail (q:Poly)(e:Exp)(i j:Nat)(s:NP):NP:=match q.drop i with
 | []=>s
 | a::as=>outerPair q as e (innerPair a (q.drop j) e s)
theorem qTail0 (q:Poly)(e:Exp)(i:Nat)(s:NP):qTail q e i 0 s=outerPair q (q.drop i) e s:=by
 unfold qTail;cases h:q.drop i <;> simp [outerPair]

theorem coeffQ_value (n i j:Nat)(q:Poly)(e:Exp)(s:NP)(hq:allShape n q)(he:e.length=n)(hi:i≤q.length)(hj:j≤q.length):
 program.value 19 [.nat n,polyV q,xv e,.nat i,.nat j,pv s]=some (pv (qTail q e i j s)):=by
 induction hh:q.length-i generalizing i j s with
 | zero=>
   have heq:i=q.length:=by omega
   subst i
   rw [f_coeffQ];simp [coeffQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,pv,lengthEvent,qTail]
 | succ k ih=>
   have hli:i<q.length:=by omega
   have hnei:i≠q.length:=by omega
   have hk:q.length-(i+1)=k:=by omega
   let a:=q[i]
   have hma:a∈q:=List.getElem_mem hli
   have hla:=hq a hma
   have gi:=rawMap termV q i hli
   have di:=List.drop_eq_getElem_cons hli
   induction hjj:q.length-j generalizing j s with
   | zero=>
     have heq:j=q.length:=by omega
     subst j
     have hre:=ih (i+1) 0 s (by omega) (by omega) hk
     have hre':program.value 19 [.nat n,.tuple (q.map termV),.tuple (e.map Value.nat),.nat (i+1),.nat 0,pv s]=some (pv (qTail q e (i+1) 0 s)):=hre
     have hstep:qTail q e i q.length s=qTail q e (i+1) 0 s:=by rw [qTail0];unfold qTail;rw [di];simp [innerPair]
     simp only [pv] at hre'
     rw [hstep,f_coeffQ];simp [coeffQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,pv,lengthEvent,hli,hnei,hre']
   | succ l ihj=>
     have hlj:j<q.length:=by omega
     have hnej:j≠q.length:=by omega
     let b:=q[j]
     have hmb:b∈q:=List.getElem_mem hlj
     have hlb:=hq b hmb
     have gj:=rawMap termV q j hlj
     have dj:=List.drop_eq_getElem_cons hlj
     have hSum:=sumEQ_value n 0 a.1 b.1 e hla hlb he (by omega)
     have hSum':program.value 11 [.nat n,.tuple (a.1.map Value.nat),.tuple (b.1.map Value.nat),.tuple (e.map Value.nat),.nat 0]=some (tv (decide (expAdd a.1 b.1=e))):=by simpa [xv] using hSum
     by_cases hEq:expAdd a.1 b.1=e
     · let u:=plusP s (timesP a.2 b.2)
       have hre:=ihj (j+1) u (by omega) (by omega)
       have hmul:=pair_mul_value a.2 b.2
       have hadd:=pair_add_value s (timesP a.2 b.2)
       have hre':program.value 19 [.nat n,.tuple (q.map termV),.tuple (e.map Value.nat),.nat i,.nat (j+1),pv u]=some (pv (qTail q e i (j+1) u)):=hre
       have hstep:qTail q e i j s=qTail q e i (j+1) u:=by unfold qTail;rw [di,dj];simp [innerPair,hEq,a,b,u]
       simp only [pv,a,b,u] at hmul hadd hre'
       rw [hstep,f_coeffQ];simp [coeffQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,termV,pv,getEvent,lengthEvent,hli,hnei,hlj,hnej,gi,gj,hSum',hEq,hmul,hadd,hre',a,b,u]
     · have hre:=ihj (j+1) s (by omega) (by omega)
       have hre':program.value 19 [.nat n,.tuple (q.map termV),.tuple (e.map Value.nat),.nat i,.nat (j+1),pv s]=some (pv (qTail q e i (j+1) s)):=hre
       have hstep:qTail q e i j s=qTail q e i (j+1) s:=by unfold qTail;rw [di,dj];simp [innerPair,hEq,a,b]
       simp only [pv] at hre'
       rw [hstep,f_coeffQ];simp [coeffQBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,xv,termV,pv,getEvent,lengthEvent,hli,hnei,hlj,hnej,gi,gj,hSum',hEq,hre',a,b]
theorem coeffW_value (n i:Nat)(W:Squares)(e:Exp)(s:NP)(hW:weightsShape n W)(he:e.length=n)(hi:i≤W.length):
 program.value 20 [.nat n,weightsV W,xv e,.nat i,pv s]=some (pv (weightedPair (W.drop i) e s)):=by
 induction hh:W.length-i generalizing i s with
 | zero=>
   have hEq:i=W.length:=by omega
   subst i
   rw [f_coeffW];simp [coeffWBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,weightsV,xv,pv,lengthEvent,weightedPair]
 | succ k ih=>
   have hl:i<W.length:=by omega
   have hne:i≠W.length:=by omega
   let r:=W[i]
   have hm:r∈W:=List.getElem_mem hl
   have hq:=hW r hm
   have hget:=rawMap rowV W i hl
   have hdrop:=List.drop_eq_getElem_cons hl
   let z:=outerPair r.2 r.2 e zeroP
   let u:=plusP s (scaleP r.1 z)
   have hqv:=coeffQ_value n 0 0 r.2 e zeroP hq he (by omega) (by omega)
   have hqv':program.value 19 [.nat n,polyV r.2,xv e,.nat 0,.nat 0,pv zeroP]=some (pv z):=by simpa [qTail0,z] using hqv
   have hs:=pair_scale_value r.1 z
   have ha:=pair_add_value s (scaleP r.1 z)
   have hre:=ih (i+1) u (by omega) (by omega)
   have hstep:weightedPair (W.drop i) e s=weightedPair (W.drop (i+1)) e u:=by rw [hdrop];rfl
   simp only [pv,weightsV,polyV,xv,z,u,r,zeroP] at hqv' hs ha hre
   rw [hstep,f_coeffW];simp [coeffWBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,weightsV,rowV,polyV,xv,pv,getEvent,lengthEvent,hget,hl,hne,hqv',hs,ha,hre,z,u,r,zeroP]

#print axioms coeffP_value
#print axioms coeffQ_value
#print axioms coeffW_value
end LoomE4.SOS662
