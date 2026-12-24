import Weight646
import Bit646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 40000
set_option maxHeartbeats 24000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def phaseWord (B:Nat):Pair:=sumB 23 u+qB B+sumB 2 (aB B)+sumB 3 (gB B)+eqBill B+xorBill B
def plainWordBill (B r:Nat):Pair:=Common650.splitBill r (phaseWord B) (term13 B)
def no : Value:=.case truth 0 .empty
def yes : Value:=.case truth 1 .empty
def outcomeNat (n:Nat)(v:Value):Prop:=v=no ∨ ∃ a≤n,v=.nat a
theorem from_eval {P:Program}{env:List Value}{e:Expr}{v:Value}{b:Pair}{t:Tariff}{o:Oracle}{fuel:Nat}
 {a:Out}(h:eval t o env fuel e=some a)(hc:Checks P a.asks)(hv:a.v=v)(hb:a.b≤b):BExpr P env e v b:=by
 subst v;exact (eval_sound P t o env fuel e a h hc).weaken hb

theorem bitAt_bound (w:List Nat)(i:Nat)(hw:∀ b∈w,b≤1)(hi:i<w.length):atN w i≤1:=by
 unfold atN;rw [List.getElem?_eq_getElem hi];exact hw _ (List.getElem_mem hi)
theorem widthAt (B:Nat)(w:List Nat)(i:Nat)(hw:∀ b∈w,b≤1)(hi:i<w.length)(hB:1≤B):bits (atN w i)≤B:=
 Nat.le_trans (bits_mono (bitAt_bound w i hw hi)) hB

theorem plainWord_call (B n i a:Nat)(x y z:List Nat)
 (hxl:x.length=n)(hyl:y.length=n)(hzl:z.length=n)
 (hx:∀ b∈x,b≤1)(hy:∀ b∈y,b≤1)(hz:∀ b∈z,b≤1)
 (hi:i≤n)(ha:a≤i)(hn:bits n≤B)(hB:1≤B):
 ∃ v,outcomeNat n v ∧ BCall program 15 [rowV x,rowV y,rowV z,.nat n,.nat i,.nat a] v (plainWordBill B (n-i)):=by
 induction hh:n-i generalizing i a with
 | zero=>
   have heq:i=n:=by omega
   subst i
   refine ⟨.nat a,Or.inr ⟨a,ha,rfl⟩,plainWordDef,plainWordBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=40)
   · simp [plainWordBody,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok]; exact ⟨leR _,leR _,cmpQ_bound hn hn,leR _,trivial⟩
   · rfl
   · simp [plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,eqBill,xorBill,cmpBill,Pair.le_def]
     omega
 | succ k ih=>
   have hlt:i<n:=by omega
   have hk:n-(i+1)=k:=by omega
   have hxi:i<x.length:=hxl ▸ hlt
   have hyi:i<y.length:=hyl ▸ hlt
   have hzi:i<z.length:=hzl ▸ hlt
   have hxb:atN x i<2:=by have:=bitAt_bound x i hx hxi;omega
   have hyb:atN y i<2:=by have:=bitAt_bound y i hy hyi;omega
   have hzb:atN z i≤1:=bitAt_bound z i hz hzi
   have hwX:bits (atN z i)≤B:=widthAt B z i hz hzi hB
   have hwXor:bits ((atN x i+atN y i)%2)≤B:=Nat.le_trans (bits_mono (by omega : (atN x i+atN y i)%2≤1)) hB
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤n)) hn
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hn
   have hab:bits a≤B:=Nat.le_trans (bits_mono (by omega : a≤n)) hn
   have hab2:bits (a+atN z i)≤B:=Nat.le_trans (bits_mono (by omega : a+atN z i≤n)) hn
   have hxor:=xor_call hxb hyb hB
   have heq:=eq_call hwX hwXor
   obtain ⟨v,hv,hr⟩:=ih (i+1) (a+atN z i) (by omega) (by omega) hk
   let r:=plainWordBill B k
   let o:Oracle:=fun f _=>
    if f=0 then some (.case truth (if atN z i=(atN x i+atN y i)%2 then 1 else 0) .empty,eqBill B)
    else if f=3 then some (.nat ((atN x i+atN y i)%2),xorBill B)
    else if f=15 then some (v,r)
    else none
   by_cases hmatch:atN z i=(atN x i+atN y i)%2
   · refine ⟨v,hv,plainWordDef,plainWordBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=70)
     · simp [plainWordBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_row x i hxi,get_row y i hyi,get_row z i hzi,o,app,nil,hlt,hmatch] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hn | exact add_bound hcur hB hnext | (simpa [hmatch] using add_bound hab hwX hab2) | exact hxor | (simpa [hmatch,truth,Value.empty] using heq) | (simpa [r,hk,hmatch] using hr) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,r]
       simp [plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
       omega
   · refine ⟨no,Or.inl rfl,plainWordDef,plainWordBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=70)
     · simp [plainWordBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_row x i hxi,get_row y i hyi,get_row z i hzi,o,app,nil,hlt,hmatch] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmpQ_bound hcur hn | exact hxor | (simpa [hmatch,truth,Value.empty] using heq) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
       omega
#print axioms plainWord_call
end LoomE3.Code646
