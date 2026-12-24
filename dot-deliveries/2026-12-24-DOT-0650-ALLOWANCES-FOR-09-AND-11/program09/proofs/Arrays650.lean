import Signed650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def maskStep (B:Nat):Pair:=bill B 14 1 1 0 1 0 0 0+scalarBill B
def arrEnd (B:Nat):Pair:=bill B 3 1 0 0 0 0 0 0
def maskScanBill (B k:Nat):Pair:=splitBill k (maskStep B) (arrEnd B)
def maskBill (B n:Nat):Pair:=bill B 8 0 0 0 0 1 0 0+scalarBill B+maskScanBill B n
theorem maskScan_call (B i:Nat)(xs:List Nat)(hi:i≤xs.length)(hxs:∀ x∈xs,bits x≤B)(hn:bits xs.length≤B)(hB:bits 6≤B):
 ∃ v,boolOut v ∧ BCall program 16 [nv xs,.nat xs.length,.nat i] v (maskScanBill B (xs.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 induction hh:xs.length-i generalizing i with
 | zero=>
   have he:i=xs.length:=by omega
   subst i
   refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=maskLoopBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=50)
   · simp [maskLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmp_bound hn hn,leR _,trivial⟩
   · rfl
   · simp [maskScanBill,split_zero,arrEnd,bill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<xs.length:=by omega
   have hk:xs.length-(i+1)=k:=by omega
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hn
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤xs.length)) hn
   let x:=atN xs i
   have hmem:x∈xs:=by simp [x,atN,List.getElem?_eq_getElem hlt,List.getElem_mem]
   have hxb:=hxs x hmem
   have hb1':bits 1≤B:=hb1
   have hle:=le_call hxb hb1'
   have hg:getEvent (.tuple (xs.map Value.nat)) (.nat i)=(.known .getInside (2+bits i) 0,.nat x):=getN xs i hlt
   obtain ⟨v,hv,hr⟩:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f vs=>if f=16 then some (v,maskScanBill B k) else oracleScalar B f vs
   by_cases hx:x≤1
   · refine ⟨v,hv,?_⟩
     apply from_call (e:=maskLoopBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=65)
     · simp [maskLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,nv,oracleScalar,o,hlt,hx] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmp_bound hcur hn | exact add_bound hcur hb1 hnext | exact get_inside_bound hcur | (simpa [flag,yes,no,truth,Value.empty,hx] using hle) | (simpa [nv] using hr) | exact True.intro | apply And.intro
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,maskScanBill]
       rw [split_succ];simp [maskStep,arrEnd,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
   · refine ⟨no,Or.inr rfl,?_⟩
     apply from_call (e:=maskLoopBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=65)
     · simp [maskLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,nv,oracleScalar,o,hlt,hx] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmp_bound hcur hn | exact get_inside_bound hcur | (simpa [flag,yes,no,truth,Value.empty,hx] using hle) | exact True.intro | apply And.intro
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,maskScanBill]
       rw [split_succ];simp [maskStep,arrEnd,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
theorem mask_call (B n:Nat)(xs:List Nat)(hl:xs.length=n)(hxs:∀ x∈xs,bits x≤B)(hn:bits n≤B)(hB:bits 6≤B):
 ∃ v,boolOut v ∧ BCall program 15 [nv xs,.nat n] v (maskBill B n):=by
 subst n
 obtain ⟨v,hv,hr⟩:=maskScan_call B 0 xs (Nat.zero_le _) hxs hn hB
 have heq:=eq_call hn hn
 let o:Oracle:=fun f vs=>if f=16 then some (v,maskScanBill B xs.length) else oracleScalar B f vs
 refine ⟨v,hv,?_⟩
 apply from_call (e:=maskBody) rfl
 apply from_eval (t:=tariff B) (o:=o) (fuel:=60)
 · simp [maskBody,eval,args,oracleScalar,o,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,len_tariff,nv,lengthEvent] <;> rfl
 · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
   repeat' first | exact leR _ | exact len_bound hn | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv] using hr) | exact True.intro | apply And.intro
 · rfl
 · simp [seq,emit,cons,outArgs,fixed,app,nil,maskBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega

def potStep (B:Nat):Pair:=bill B 13 1 1 0 1 0 0 0+signedBill B
def potScanBill (B k:Nat):Pair:=splitBill k (potStep B) (arrEnd B)
def potBill (B n:Nat):Pair:=bill B 8 0 0 0 0 1 0 0+scalarBill B+potScanBill B n
theorem potScan_call (B i:Nat)(xs:List (Nat×Nat))(hi:i≤xs.length)(hxs:∀ x∈xs,bits x.1≤B ∧ bits x.2≤B)(hn:bits xs.length≤B)(hB:bits 6≤B):
 ∃ v,boolOut v ∧ BCall program 21 [pvs xs,.nat xs.length,.nat i] v (potScanBill B (xs.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 induction hh:xs.length-i generalizing i with
 | zero=>
   have he:i=xs.length:=by omega
   subst i
   refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=potLoopBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=50)
   · simp [potLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmp_bound hn hn,leR _,trivial⟩
   · rfl
   · simp [potScanBill,split_zero,arrEnd,bill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<xs.length:=by omega
   have hk:xs.length-(i+1)=k:=by omega
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hn
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤xs.length)) hn
   let x:=atP xs i
   have hmem:x∈xs:=by simp [x,atP,List.getElem?_eq_getElem hlt,List.getElem_mem]
   have hxB:=hxs x hmem
   have hsg:=signed_call hxB.1 hxB.2 hB
   have hg:getEvent (.tuple (xs.map pv)) (.nat i)=(.known .getInside (2+bits i) 0,pv x):=getP xs i hlt
   obtain ⟨v,hv,hr⟩:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f vs=>if f=21 then some (v,potScanBill B k) else if f=22 then some (flag (decide (x.1=0∨x.2=0)),signedBill B) else oracleScalar B f vs
   by_cases hx:x.1=0∨x.2=0
   · refine ⟨v,hv,?_⟩
     apply from_call (e:=potLoopBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=65)
     · simp [potLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,pvs,oracleScalar,o,hlt,hx] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmp_bound hcur hn | exact add_bound hcur hb1 hnext | exact get_inside_bound hcur | (simpa [flag,yes,no,truth,Value.empty,hx,pv] using hsg) | (simpa [pvs] using hr) | exact True.intro | apply And.intro
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,potScanBill]
       rw [split_succ];simp [potStep,arrEnd,bill,scalarBill,signedBill,natokBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
   · refine ⟨no,Or.inr rfl,?_⟩
     apply from_call (e:=potLoopBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=65)
     · simp [potLoopBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,pvs,oracleScalar,o,hlt,hx] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmp_bound hcur hn | exact get_inside_bound hcur | (simpa [flag,yes,no,truth,Value.empty,hx,pv] using hsg) | exact True.intro | apply And.intro
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,potScanBill]
       rw [split_succ];simp [potStep,arrEnd,bill,scalarBill,signedBill,natokBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
theorem pot_call (B n:Nat)(xs:List (Nat×Nat))(hl:xs.length=n)(hxs:∀ x∈xs,bits x.1≤B ∧ bits x.2≤B)(hn:bits n≤B)(hB:bits 6≤B):
 ∃ v,boolOut v ∧ BCall program 20 [pvs xs,.nat n] v (potBill B n):=by
 subst n
 obtain ⟨v,hv,hr⟩:=potScan_call B 0 xs (Nat.zero_le _) hxs hn hB
 have heq:=eq_call hn hn
 let o:Oracle:=fun f vs=>if f=21 then some (v,potScanBill B xs.length) else oracleScalar B f vs
 refine ⟨v,hv,?_⟩
 apply from_call (e:=potBody) rfl
 apply from_eval (t:=tariff B) (o:=o) (fuel:=60)
 · simp [potBody,eval,args,oracleScalar,o,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,len_tariff,pvs,lengthEvent] <;> rfl
 · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
   repeat' first | exact leR _ | exact len_bound hn | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [pvs] using hr) | exact True.intro | apply And.intro
 · rfl
 · simp [seq,emit,cons,outArgs,fixed,app,nil,potBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms mask_call
#print axioms pot_call
end LoomE3.Walk650
