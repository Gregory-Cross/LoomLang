import SOSVectors662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem hasKey_value (n i:Nat)(K:List Exp)(e:Exp)(hK:∀ k∈K,k.length=n)(he:e.length=n)(hi:i≤K.length):
 program.value 9 [.nat n,keysV K,xv e,.nat i]=some (tv (decide (e∈K.drop i))):=by
 induction hh:K.length-i generalizing i with
 | zero=>
   have heq:i=K.length:=by omega
   subst i
   rw [f_hasKey];simp [hasKeyBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent]
 | succ k ih=>
   have hl:i<K.length:=by omega
   have hn:i≠K.length:=by omega
   let u:=K[i]
   have hu:=hK u (List.getElem_mem hl)
   have hg:=rawMap xv K i hl
   have hd:=List.drop_eq_getElem_cons hl
   have hv:=vecEQ_value n 0 u e hu he (by omega)
   have hv':program.value 2 [.nat n,xv u,xv e,.nat 0]=some (tv (decide (u=e))):=by simpa using hv
   have hr:=ih (i+1) (by omega) (by omega)
   simp only [keysV] at hr
   have hfull : e∈K.drop i ↔ e=u ∨ e∈K.drop (i+1) := by
     rw [hd]; simp only [List.mem_cons,u]
   simp only [hfull]
   by_cases heq:u=e
   · have hsym:e=u:=heq.symm
     have hself : program.value 2 [.nat n,xv e,xv e,.nat 0]=some (tv true) := by simpa [heq] using hv'
     simp only [hsym,true_or,decide_true]
     rw [f_hasKey];simp [hself,hasKeyBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,hg,hl,hn,hv',u,heq]
   · have hn':e≠u:=Ne.symm heq
     by_cases hr':e∈K.drop (i+1) <;>
       rw [f_hasKey] <;> simp [hasKeyBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,hg,hl,hn,hv',hr,u,heq,hn',hr']

theorem hasSum_value (n i:Nat)(K:List Exp)(a b:Exp)(hK:∀ k∈K,k.length=n)(ha:a.length=n)(hb:b.length=n)(hi:i≤K.length):
 program.value 12 [.nat n,keysV K,xv a,xv b,.nat i]=some (tv (decide (expAdd a b∈K.drop i))):=by
 induction hh:K.length-i generalizing i with
 | zero=>
   have heq:i=K.length:=by omega
   subst i
   rw [f_hasSum];simp [hasSumBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent]
 | succ k ih=>
   have hl:i<K.length:=by omega
   have hn:i≠K.length:=by omega
   let u:=K[i]
   have hu:=hK u (List.getElem_mem hl)
   have hg:=rawMap xv K i hl
   have hd:=List.drop_eq_getElem_cons hl
   have hv:=sumEQ_value n 0 a b u ha hb hu (by omega)
   have hv':program.value 11 [.nat n,xv a,xv b,xv u,.nat 0]=some (tv (decide (expAdd a b=u))):=by simpa using hv
   have hr:=ih (i+1) (by omega) (by omega)
   simp only [keysV] at hr
   have hfull : expAdd a b∈K.drop i ↔ expAdd a b=u ∨ expAdd a b∈K.drop (i+1) := by
     rw [hd]; simp only [List.mem_cons,u]
   simp only [hfull]
   by_cases heq:expAdd a b=u
   · rw [f_hasSum];simp [hasSumBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,hg,hl,hn,hv',u,heq]
   · by_cases hr':expAdd a b∈K.drop (i+1) <;>
       rw [f_hasSum] <;> simp [hasSumBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,keysV,lengthEvent,getEvent,hg,hl,hn,hv',hr,u,heq,hr']

def coversPBool (P:Poly)(K:List Exp):Bool:=P.all fun t=>decide (t.1∈K)
theorem coversP_value (n i:Nat)(P:Poly)(K:List Exp)(hP:allShape n P)(hK:∀ k∈K,k.length=n)(hi:i≤P.length):
 program.value 10 [.nat n,polyV P,keysV K,.nat i]=some (tv (coversPBool (P.drop i) K)):=by
 induction hh:P.length-i generalizing i with
 | zero=>
   have heq:i=P.length:=by omega
   subst i
   rw [f_coversP];simp [coversPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,lengthEvent,coversPBool]
 | succ k ih=>
   have hl:i<P.length:=by omega
   have hn:i≠P.length:=by omega
   let t:=P[i]
   have ht:=hP t (List.getElem_mem hl)
   have hg:=rawMap termV P i hl
   have hd:=List.drop_eq_getElem_cons hl
   have hv:=hasKey_value n 0 K t.1 hK ht (by omega)
   have hv':program.value 9 [.nat n,keysV K,xv t.1,.nat 0]=some (tv (decide (t.1∈K))):=by simpa using hv
   have hr:=ih (i+1) (by omega) (by omega)
   simp only [polyV] at hr
   have hfull : coversPBool (P.drop i) K = (decide (t.1∈K) && coversPBool (P.drop (i+1)) K) := by
     rw [hd]; rfl
   rw [hfull]
   by_cases heq:t.1∈K
   · by_cases hr':coversPBool (P.drop (i+1)) K=true <;>
     rw [f_coversP] <;> simp [coversPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,termV,getEvent,lengthEvent,hg,hl,hn,hv',hr,t,heq,hr']
   · rw [f_coversP];simp [coversPBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,termV,getEvent,lengthEvent,hg,hl,hn,hv',t,heq]

def innerCover (a:Term)(q:Poly)(K:List Exp):Bool:=q.all fun b=>decide (expAdd a.1 b.1∈K)
def outerCover (q outer:Poly)(K:List Exp):Bool:=outer.all fun a=>innerCover a q K
def pairTail (q:Poly)(K:List Exp)(i j:Nat):Bool:=match q.drop i with
 | []=>true
 | a::as=>innerCover a (q.drop j) K && outerCover q as K
theorem pairTail0 (q:Poly)(K:List Exp)(i:Nat):pairTail q K i 0=outerCover q (q.drop i) K:=by unfold pairTail;cases q.drop i <;> rfl

theorem coversPairs_value (n i j:Nat)(q:Poly)(K:List Exp)(hq:allShape n q)(hK:∀ k∈K,k.length=n)(hi:i≤q.length)(hj:j≤q.length):
 program.value 13 [.nat n,polyV q,keysV K,.nat i,.nat j]=some (tv (pairTail q K i j)):=by
 induction hh:q.length-i generalizing i j with
 | zero=>
   have heq:i=q.length:=by omega
   subst i
   rw [f_coversPairs];simp [coversPairsBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,lengthEvent,pairTail]
 | succ k ih=>
   have hli:i<q.length:=by omega
   have hnei:i≠q.length:=by omega
   let a:=q[i]
   have ha:=hq a (List.getElem_mem hli)
   have gi:=rawMap termV q i hli
   have di:=List.drop_eq_getElem_cons hli
   induction hjj:q.length-j generalizing j with
   | zero=>
     have heq:j=q.length:=by omega
     subst j
     have hr:=ih (i+1) 0 (by omega) (by omega) (by omega)
     simp only [polyV] at hr
     have hfull : pairTail q K i q.length = pairTail q K (i+1) 0 := by
       rw [pairTail0]
       unfold pairTail
       rw [di]
       simp [innerCover]
     rw [hfull, f_coversPairs]
     by_cases hnext:pairTail q K (i+1) 0=true <;>
       simp [coversPairsBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,lengthEvent,hli,hnei,hr,hnext]
   | succ l ihj=>
     have hlj:j<q.length:=by omega
     have hnej:j≠q.length:=by omega
     let b:=q[j]
     have hb:=hq b (List.getElem_mem hlj)
     have gj:=rawMap termV q j hlj
     have dj:=List.drop_eq_getElem_cons hlj
     have hv:=hasSum_value n 0 K a.1 b.1 hK ha hb (by omega)
     have hv':program.value 12 [.nat n,keysV K,xv a.1,xv b.1,.nat 0]=some (tv (decide (expAdd a.1 b.1∈K))):=by simpa using hv
     have hr:=ihj (j+1) (by omega) (by omega)
     simp only [polyV] at hr
     have hfull : pairTail q K i j = (decide (expAdd a.1 b.1∈K) && pairTail q K i (j+1)) := by
       unfold pairTail
       rw [di,dj]
       simp only [innerCover,List.all_cons,Bool.and_assoc,a,b]
     rw [hfull]
     by_cases heq:expAdd a.1 b.1∈K
     · by_cases hnext:pairTail q K i (j+1)=true <;>
       rw [f_coversPairs] <;> simp [coversPairsBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,termV,getEvent,lengthEvent,hli,hnei,hlj,hnej,gi,gj,hv',hr,a,b,heq,hnext]
     · rw [f_coversPairs];simp [coversPairsBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,polyV,termV,getEvent,lengthEvent,hli,hnei,hlj,hnej,gi,gj,hv',a,b,heq]

def coversWBool (W:Squares)(K:List Exp):Bool:=W.all fun r=>outerCover r.2 r.2 K
theorem coversW_value (n i:Nat)(W:Squares)(K:List Exp)(hW:weightsShape n W)(hK:∀ k∈K,k.length=n)(hi:i≤W.length):
 program.value 14 [.nat n,weightsV W,keysV K,.nat i]=some (tv (coversWBool (W.drop i) K)):=by
 induction hh:W.length-i generalizing i with
 | zero=>
   have heq:i=W.length:=by omega
   subst i
   rw [f_coversW];simp [coversWBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,weightsV,lengthEvent,coversWBool]
 | succ k ih=>
   have hl:i<W.length:=by omega
   have hn:i≠W.length:=by omega
   let r:=W[i]
   have hq:=hW r (List.getElem_mem hl)
   have hg:=rawMap rowV W i hl
   have hd:=List.drop_eq_getElem_cons hl
   have hv:=coversPairs_value n 0 0 r.2 K hq hK (by omega) (by omega)
   have hv':program.value 13 [.nat n,polyV r.2,keysV K,.nat 0,.nat 0]=some (tv (outerCover r.2 r.2 K)):=by simpa [pairTail0] using hv
   have hr:=ih (i+1) (by omega) (by omega)
   simp only [weightsV] at hr
   have hfull : coversWBool (W.drop i) K = (outerCover r.2 r.2 K && coversWBool (W.drop (i+1)) K) := by
     rw [hd]; rfl
   rw [hfull]
   by_cases heq:outerCover r.2 r.2 K=true
   · by_cases hr':coversWBool (W.drop (i+1)) K=true <;>
       rw [f_coversW] <;> simp [coversWBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,weightsV,rowV,getEvent,lengthEvent,hg,hl,hn,hv',hr,r,heq,hr']
   · rw [f_coversW];simp [coversWBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,weightsV,rowV,getEvent,lengthEvent,hg,hl,hn,hv',r,heq]

theorem coversP_sound {P:Poly}{K:List Exp}(h:coversPBool P K=true):covers P K:=by
 intro t ht
 have h':=List.all_eq_true.mp h t ht
 exact of_decide_eq_true h'
theorem coversW_sound {W:Squares}{K:List Exp}(h:coversWBool W K=true):pairCover W K:=by
 intro r hr a ha b hb
 have h1:=List.all_eq_true.mp h r hr
 have h2:=List.all_eq_true.mp h1 a ha
 have h3:=List.all_eq_true.mp h2 b hb
 exact of_decide_eq_true h3
#print axioms coversP_value
#print axioms coversW_value
end LoomE4.SOS662
