import SOSCoeffs662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def allPairs (P:Poly)(W:Squares)(K:List Exp):Bool:=K.all fun e=>
 let a:=coeffFirst P e
 let b:=weightedPair W e zeroP
 decide (a.1+b.2=a.2+b.1)

theorem allEqual_value (n i:Nat)(P:Poly)(W:Squares)(K:List Exp)(hP:allShape n P)(hW:weightsShape n W)(hK:∀ e∈K,e.length=n)(hi:i≤K.length):
 program.value 22 [.nat n,polyV P,weightsV W,keysV K,.nat i]=some (tv (allPairs P W (K.drop i))):=by
 induction hh:K.length-i generalizing i with
 | zero=>
   have he:i=K.length:=by omega
   subst i
   rw [f_allEqual];simp [allEqualBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,allPairs]
 | succ k ih=>
   have hl:i<K.length:=by omega
   have hne:i≠K.length:=by omega
   let e:=K[i]
   have hmem:e∈K:=List.getElem_mem hl
   have he:=hK e hmem
   let a:=coeffFirst P e
   let b:=weightedPair W e zeroP
   have hp:=coeffP_value n 0 P e hP he (by omega)
   have hw:=coeffW_value n 0 W e zeroP hW he (by omega)
   have hp':program.value 18 [.nat n,.tuple (P.map termV),xv e,.nat 0]=some (pv a):=by simpa [a,polyV] using hp
   have hw':program.value 20 [.nat n,.tuple (W.map rowV),xv e,.nat 0,pv zeroP]=some (pv b):=by simpa [b,weightsV] using hw
   have hs:=pair_same_value a b
   have hget:=rawMap xv K i hl
   have hdrop:=List.drop_eq_getElem_cons hl
   have hre:=ih (i+1) (by omega) (by omega)
   simp only [pv,zeroP,a,b,e] at hp' hw' hs
   simp only [keysV,polyV,weightsV] at hre
   have hstep:allPairs P W (K.drop i)=(decide (a.1+b.2=a.2+b.1) && allPairs P W (K.drop (i+1))):=by rw [hdrop];rfl
   rw [hstep]
   by_cases hEq:a.1+b.2=a.2+b.1
   · simp only [a,b,e,zeroP] at hEq
     by_cases hr:allPairs P W (K.drop (i+1))=true <;>
     rw [f_allEqual] <;> simp [allEqualBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,polyV,weightsV,hget,hl,hne,hp',hw',pv,zeroP,hs,hEq,hre,a,b,e,hr]
   · simp only [a,b,e,zeroP] at hEq
     rw [f_allEqual];simp [allEqualBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,polyV,weightsV,hget,hl,hne,hp',hw',pv,zeroP,hs,hEq,a,b,e]

#print axioms allEqual_value
end LoomE4.SOS662
