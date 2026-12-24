import PairLoop646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def blocksUnit (B:Nat):Pair:=sumB 26 u+qB B+sumB 2 (aB B)+gB B+lB B+eqBill B
def blocksEnd (B:Nat):Pair:=sumB 5 u+qB B+lB B+eqBill B
def blocksBill (B n m j:Nat):Pair:=
 Common650.splitBill (m-j) (blocksUnit B) (blocksEnd B)+
 sumB (2^m-2^j) (loopSeg B n)+sumB (m-j) (term13 B)
theorem sumB_add (a b:Nat)(p:Pair):sumB (a+b) p=sumB a p+sumB b p:=by apply Pair.ext' <;> simp [sumB,Nat.add_mul]
theorem blocksBill_step (B n m j:Nat)(hj:j<m):
 blocksBill B n m j=blocksUnit B+loopBill B n (2^j)+blocksBill B n m (j+1):=by
 have hp:2^(j+1)≤2^m:=Nat.pow_le_pow_right (by decide) (by omega)
 have he:2^m-2^j=2^j+(2^m-2^(j+1)):=by
   rw [Nat.pow_succ] at hp ⊢;omega
 unfold blocksBill loopBill
 rw [he,show m-j=(m-(j+1))+1 by omega]
 apply Pair.ext' <;> simp [Common650.splitBill,Common650.scale,sumB,Nat.add_mul] <;> omega
theorem blocks_call (B n d m j:Nat)(w G:List (List Nat))
 (hw:∀ z∈w,z.length=n ∧ ∀ b∈z,b≤1)(hG:∀ z∈G,z.length=n ∧ ∀ b∈z,b≤1)
 (hwl:w.length=2^m)(hGl:G.length=m)(hj:j≤m)
 (hW:bits (2^m)≤B)(hm:bits m≤B)(hn:bits n≤B)(hd:bits d≤B)(hB:1≤B):
 ∃ v,truthOut v ∧ BCall program 18 [rowsV w,rowsV G,.nat n,.nat m,.nat d,.nat j,.nat (2^j)] v (blocksBill B n m j):=by
 induction hh:m-j generalizing j with
 | zero=>
   have hEq:j=m:=by omega
   subst j
   let o:Oracle:=fun f _=>if f=0 then some (yes,eqBill B) else none
   have heq:=eq_call hW hW
   refine ⟨yes,Or.inr (Or.inl rfl),blocksDef,blocksBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   apply from_eval (t:=tariff B) (o:=o) (fuel:=70)
   · simp [blocksBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,len_tariff,app,nil,o,rowsV,lengthEvent,hwl] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact cmpQ_bound hm hm | (simpa [yes,truth,Value.empty] using heq) | exact True.intro | apply And.intro
     all_goals simp [Quote.price,Quote.known,lB,Pair.le_def] <;> omega
   · rfl
   · simp [blocksBill,blocksUnit,blocksEnd,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
 | succ k ih=>
   have hlt:j<m:=by omega
   have hj1:j+1≤m:=by omega
   have hp:2^(j+1)≤2^m:=Nat.pow_le_pow_right (by decide) hj1
   have hp':2^j+2^j≤w.length:=by rw [hwl, Nat.pow_succ] at *;omega
   have hcur:bits j≤B:=Nat.le_trans (bits_mono hj) hm
   have hnext:bits (j+1)≤B:=Nat.le_trans (bits_mono hj1) hm
   have hpow:bits (2^j)≤B:=Nat.le_trans (bits_mono (Nat.pow_le_pow_right (by decide) hj)) hW
   have hpow2:bits (2^j+2^j)≤B:=Nat.le_trans (bits_mono (by rw [←hwl];exact hp')) hW
   have hGi:j<G.length:=hGl ▸ hlt
   have hY:=hG _ (atRow_mem G j hGi)
   obtain ⟨q,hq,hqc⟩:=pairLoop_call B n d (2^j) (2^j) 0 w (atRow G j) hw hY.1 hY.2 hp' (Nat.zero_le _) (by rwa [hwl]) hn hd hB
   have hk:m-(j+1)=k:=by omega
   obtain ⟨r,hr,hrc⟩:=ih (j+1) hj1 hk
   let o:Oracle:=fun f _=>if f=17 then some (q,loopBill B n (2^j)) else if f=18 then some (r,blocksBill B n m (j+1)) else none
   rcases hq with h|h|h
   · subst q
     refine ⟨no,Or.inl rfl,blocksDef,blocksBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
     · simp [blocksBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows G j hGi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hm | (simpa [no,yes,truth,Value.empty] using hqc) | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · rw [blocksBill_step B n m j hlt]
       simp [seq,emit,cons,outArgs,fixed,app,nil,blocksUnit,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
   · subst q
     refine ⟨r,hr,blocksDef,blocksBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
     · simp [blocksBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows G j hGi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hm | exact add_bound hcur hB hnext | exact add_bound hpow hpow hpow2 | (simpa [no,yes,truth,Value.empty] using hqc) | (simpa [Nat.pow_succ,Nat.mul_two] using hrc) | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · rw [blocksBill_step B n m j hlt]
       simp [seq,emit,cons,outArgs,fixed,app,nil,blocksUnit,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
   · subst q
     refine ⟨.none,Or.inr (Or.inr rfl),blocksDef,blocksBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
     · simp [blocksBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,Value.none,option,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_rows G j hGi,app,nil,o,hlt] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hm | (simpa [no,yes,truth,Value.empty,Value.none,option] using hqc) | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
     · rfl
     · rw [blocksBill_step B n m j hlt]
       simp [seq,emit,cons,outArgs,fixed,app,nil,blocksUnit,sumB,u,qB,aB,gB,lB,eqBill,cmpBill,Pair.le_def];omega
#print axioms blocks_call
end LoomE3.Code646
