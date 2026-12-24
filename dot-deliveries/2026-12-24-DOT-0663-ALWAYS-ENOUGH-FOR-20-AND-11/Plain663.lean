import Blocks646
import Pow646
import Weight663
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def plainOut (v:Value):Prop:=v=no ∨ v=Value.none ∨ v=.case ⟨"code",4⟩ 0 .empty
def plainBill (B n m:Nat):Pair:=
 sumB 32 u+sumB 2 (gB B)+lB B+⟨3,2⟩+sumB 2 (eqBill B)+
 sumB (m+1) (phasePow B)+vecBill B n+sumB (n+1) (phaseWeight B)+blocksBill B n m 0
theorem plain_call (B n d m:Nat)(w G:List (List Nat))
 (hw:∀ z∈w,z.length=n ∧ ∀ b∈z,b≤1)(hG:∀ z∈G,z.length=n ∧ ∀ b∈z,b≤1)
 (hwl:w.length=2^m)(hGl:G.length=m)
 (hW:bits (2^m)≤B)(hm:bits m≤B)(hn:bits n≤B)(hd:bits d≤B)(hB:1≤B):
 ∃ v,plainOut v ∧ BCall program 19 [rowsV G,.nat n,.nat m,.nat d,rowsV w] v (plainBill B n m):=by
 have hpositive:0<w.length:=by rw [hwl];exact Nat.pow_pos (by decide)
 have hrow:=hw _ (atRow_mem w 0 hpositive)
 have hget:getEvent (.tuple (w.map rowV)) (.nat 0)=(.known .getInside (2+bits 0) 0,rowV (atRow w 0)):=get_rows w 0 hpositive
 have hpow:=pow_call B m 0 1 (Nat.zero_le _) hm (by simpa using hW) hB
 have hvec:=vec_call (B:=B) (atRow w 0) hrow.1 (fun b hb=>Nat.lt_succ_of_le (hrow.2 b hb)) hn hB
 obtain ⟨v,hv,hweight⟩ : ∃ v≤n,BCall program 9 [rowV (atRow w 0),.nat n,.nat 0,.nat 0] (.nat v) (sumB (n+1) (phaseWeight B)) := ⟨ones (atRow w 0) n, (weight_again B n (atRow w 0) hrow.1 hrow.2 hn hB).1, (weight_again B n (atRow w 0) hrow.1 hrow.2 hn hB).2⟩
 have heq1:=eq_call hW hW
 have hvb:bits v≤B:=Nat.le_trans (bits_mono hv) hn
 have hp0:bits 0≤B:=hB
 have heq2:=eq_call hvb hp0
 obtain ⟨r,hr,hblocks⟩:=blocks_call B n d m 0 w G hw hG hwl hGl (Nat.zero_le _) hW hm hn hd hB
 let o:Oracle:=fun f vs=>
   if f=14 then some (.nat (2^m),sumB (m+1) (phasePow B))
   else if f=6 then some (yes,vecBill B n)
   else if f=9 then some (.nat v,sumB (n+1) (phaseWeight B))
   else if f=18 then some (r,blocksBill B n m 0)
   else if f=0 then match vs with
    | [.nat a,.nat b]=>some (.case truth (if a=b then 1 else 0) .empty,eqBill B)
    | _=>none
   else none
 by_cases hzero:v=0
 · rcases hr with h|h|h
   · subst r
     refine ⟨no,Or.inl rfl,plainDef,plainBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=120)
     · simp [plainBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,len_tariff,hget,rowsV,lengthEvent,hwl,app,nil,o,hzero] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hpow) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hvec) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hweight) | (simpa [truth,Value.empty,hzero] using heq1) | (simpa [truth,Value.empty,hzero] using heq2) | (simpa [rowsV,truth,Value.empty,no,yes] using hblocks) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,plainBill,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
   · subst r
     refine ⟨.case ⟨"code",4⟩ 0 .empty,Or.inr (Or.inr rfl),plainDef,plainBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=120)
     · simp [plainBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,len_tariff,hget,rowsV,lengthEvent,hwl,app,nil,o,hzero,caseQuote,Value.h,tariff,Quote.known,localQuote,literalQuote,callQuote,u] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hpow) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hvec) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hweight) | (simpa [truth,Value.empty,hzero] using heq1) | (simpa [truth,Value.empty,hzero] using heq2) | (simpa [rowsV,truth,Value.empty,no,yes] using hblocks) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,plainBill,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
   · subst r
     refine ⟨.none,Or.inr (Or.inl rfl),plainDef,plainBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=120)
     · simp [plainBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,Value.none,option,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,len_tariff,hget,rowsV,lengthEvent,hwl,app,nil,o,hzero] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hpow) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hvec) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hweight) | (simpa [truth,Value.empty,hzero] using heq1) | (simpa [truth,Value.empty,hzero] using heq2) | (simpa [rowsV,truth,Value.empty,no,yes,Value.none,option] using hblocks) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,plainBill,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
 · refine ⟨no,Or.inl rfl,plainDef,plainBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   apply from_eval (t:=tariff B) (o:=o) (fuel:=120)
   · simp [plainBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,len_tariff,hget,rowsV,lengthEvent,hwl,app,nil,o,hzero] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hpow) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hvec) | (simpa [rowsV,truth,Value.empty,no,yes,hzero] using hweight) | (simpa [truth,Value.empty,hzero] using heq1) | (simpa [truth,Value.empty,hzero] using heq2) | exact True.intro | apply And.intro
     all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,plainBill,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
#print axioms plain_call
end LoomE3.Code646
