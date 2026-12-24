import PlainPair646
import Vec646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def loopSeg (B n:Nat):Pair:=sumB 23 u+qB B+sumB 2 (aB B)+sumB 2 (gB B)+pairBill B n
def loopBill (B n k:Nat):Pair:=Common650.splitBill k (loopSeg B n) (term13 B)
def atRow (w:List (List Nat))(i:Nat):List Nat:=w[i]?.getD []
theorem get_rows (w:List (List Nat))(i:Nat)(hi:i<w.length):
 getEvent (rowsV w) (.nat i) = (.known .getInside (2+bits i) 0,rowV (atRow w i)) :=by
 simp [rowsV,getEvent,atRow,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(w.map rowV).length by simp;exact hi)]
theorem atRow_mem (w:List (List Nat))(i:Nat)(hi:i<w.length):atRow w i∈w:=by
 unfold atRow;rw [List.getElem?_eq_getElem hi];exact List.getElem_mem hi

theorem pairLoop_call (B n d p q i:Nat)(w:List (List Nat))(y:List Nat)
 (hw:∀ z∈w,z.length=n ∧ ∀ b∈z,b≤1)(hyl:y.length=n)(hy:∀ b∈y,b≤1)
 (hpq:p+q≤w.length)(hi:i≤q)(hW:bits w.length≤B)(hn:bits n≤B)(hd:bits d≤B)(hB:1≤B):
 ∃ v,truthOut v ∧ BCall program 17 [rowsV w,rowV y,.nat p,.nat q,.nat n,.nat d,.nat i] v (loopBill B n (q-i)):=by
 have hq:bits q≤B:=Nat.le_trans (bits_mono (by omega : q≤w.length)) hW
 induction hh:q-i generalizing i with
 | zero=>
   have heq:i=q:=by omega
   subst i
   refine ⟨yes,Or.inr (Or.inl rfl),pairLoopDef,pairLoopBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=60)
   · simp [pairLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmpQ_bound hq hq,leR _,trivial⟩
   · rfl
   · simp [loopBill,loopSeg,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul];omega
 | succ k ih=>
   have hlt:i<q:=by omega
   have hk:q-(i+1)=k:=by omega
   have hwi:i<w.length:=by omega
   have hwpi:p+i<w.length:=by omega
   have hbPi:bits (p+i)≤B:=Nat.le_trans (bits_mono (by omega : p+i≤w.length)) hW
   have hbP:bits p≤B:=Nat.le_trans (bits_mono (by omega : p≤w.length)) hW
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hq
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤q)) hq
   have hx:=hw _ (atRow_mem w i hwi)
   have hz:=hw _ (atRow_mem w (p+i) hwpi)
   obtain ⟨v,hv,hcall⟩:=pair_call B n d (atRow w i) y (atRow w (p+i)) hx.1 hyl hz.1 hx.2 hy hz.2 hn hd hB
   obtain ⟨r,hr,hrcall⟩:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f _=>if f=16 then some (v,pairBill B n) else if f=17 then some (r,loopBill B n k) else none
   rcases hv with h|h|h
   · subst v
     refine ⟨no,Or.inl rfl,pairLoopDef,pairLoopBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
     · simp [pairLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows w i hwi,get_rows w (p+i) hwpi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hq | exact add_bound hbP hcur hbPi | exact add_bound hcur hB hnext | exact hcall | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,loopBill,loopSeg,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul];omega
   · subst v
     refine ⟨r,hr,pairLoopDef,pairLoopBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
     · simp [pairLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows w i hwi,get_rows w (p+i) hwpi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hq | exact add_bound hbP hcur hbPi | exact add_bound hcur hB hnext | exact hcall | exact hrcall | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,loopBill]
       simp [loopBill,loopSeg,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul];omega
   · subst v
     refine ⟨.none,Or.inr (Or.inr rfl),pairLoopDef,pairLoopBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
     · simp [pairLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,Value.none,option,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows w i hwi,get_rows w (p+i) hwpi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hq | exact add_bound hbP hcur hbPi | exact add_bound hcur hB hnext | exact hcall | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,loopBill,loopSeg,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul];omega
#print axioms pairLoop_call
end LoomE3.Code646
