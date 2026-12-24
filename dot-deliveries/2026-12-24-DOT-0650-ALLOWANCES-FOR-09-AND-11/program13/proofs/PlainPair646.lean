import PlainWord646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 50000
set_option maxHeartbeats 24000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def truthOut (v:Value):Prop:=v=no ∨ v=yes ∨ v=Value.none
def pairBill (B n:Nat):Pair:=sumB 24 u+lB B+sumB 4 (eqBill B)+plainWordBill B n
theorem len_tariff (B n:Nat)(s:Site):tariff B s (.known .lengthTuple (1+bits n) (bits n))=lB B:=rfl
theorem wrongLe_call (B:Nat)(hB:1≤B):BCall program 1 [.nat 0,no] .none (eqBill B):=by
 refine ⟨leDef,leBody,[.nat 0,no],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=20)
 · simp [leBody,eval,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,no,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,Quote.known,u,localQuote] <;> rfl
 · simp [emit,cons,outArgs,fixed,Ask.ok,Quote.price,Quote.known,wrongQuote,no,Value.h,Pair.le_def,qB,tariff,localQuote,u,bits] <;> omega
 · rfl
 · simp [eqBill,cmpBill,qB,u,Pair.le_def] <;> omega

def pairOracle (B n d:Nat)(v:Value)(p:Pair):Oracle :=fun f vs=>
 if f=15 then some (v,p)
 else if f=0 then match vs with
  | [.nat a,.nat b]=>some (.case truth (if a=b then 1 else 0) .empty,eqBill B)
  | _=>some (Value.none,eqBill B)
 else if f=1 then match vs with
  | [.nat a,.nat b]=>some (.case truth (if a≤b then 1 else 0) .empty,eqBill B)
  | _=>some (Value.none,eqBill B)
 else none
theorem pair_call (B n d:Nat)(x y z:List Nat)(hxl:x.length=n)(hyl:y.length=n)(hzl:z.length=n)
 (hx:∀ b∈x,b≤1)(hy:∀ b∈y,b≤1)(hz:∀ b∈z,b≤1)(hn:bits n≤B)(hd:bits d≤B)(hB:1≤B):
 ∃ v,truthOut v ∧ BCall program 16 [rowV x,rowV y,rowV z,.nat n,.nat d] v (pairBill B n):=by
 obtain ⟨v,hv,hw⟩:=plainWord_call B n 0 0 x y z hxl hyl hzl hx hy hz (Nat.zero_le _) (Nat.zero_le _) hn hB
 have hp:bits 0≤B:=hB
 have heq:=eq_call hn hn
 simp only [if_pos rfl] at heq
 have hlen:(Quote.known .lengthTuple (1+bits n) (bits n)).price≤lB B:=by simp [Quote.price,Quote.known,lB,Pair.le_def,hn] <;> omega
 let o:=pairOracle B n d v (plainWordBill B n)
 rcases hv with hno|⟨a,ha,hna⟩
 · subst v
   refine ⟨.none,Or.inr (Or.inr rfl),plainPairDef,plainPairBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
   · simp [plainPairBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,Value.none,no,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,app,nil,o,pairOracle,rowV,lengthEvent,hzl,len_tariff] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok,len_tariff]
     repeat' first | exact leR _ | exact hlen | (simpa [rowV,truth,Value.empty] using heq) | (simpa [rowV,no,truth,Value.empty] using hw) | exact wrongLe_call B hB | exact True.intro | apply And.intro
     all_goals try simp [Quote.price,Quote.known,lB,Pair.le_def] <;> omega
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
     omega
 · subst v
   have hwa:bits a≤B:=Nat.le_trans (bits_mono ha) hn
   have hle:=le_call hp hwa
   have hzero:=eq_call hwa hp
   have hdle:=le_call hd hwa
   have hle0:0≤a:=Nat.zero_le _
   by_cases hz0:a=0
   · refine ⟨yes,Or.inr (Or.inl rfl),plainPairDef,plainPairBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
     · simp [plainPairBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,app,nil,o,pairOracle,rowV,lengthEvent,hzl,len_tariff,hle0,hz0] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok,len_tariff]
       repeat' first | exact leR _ | exact hlen | (simpa [rowV,hz0,truth,Value.empty] using heq) | (simpa [rowV,hz0,no,truth,Value.empty] using hw) | (simpa [hle0,hz0,truth,Value.empty] using hle) | (simpa [hz0,truth,Value.empty] using hzero) | exact True.intro | apply And.intro
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
       omega
   · by_cases hda:d≤a
     · refine ⟨yes,Or.inr (Or.inl rfl),plainPairDef,plainPairBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
       apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
       · simp [plainPairBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,app,nil,o,pairOracle,rowV,lengthEvent,hzl,len_tariff,hle0,hz0,hda] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok,len_tariff]
         repeat' first | exact leR _ | exact hlen | (simpa [rowV,truth,Value.empty] using heq) | (simpa [rowV,no,truth,Value.empty] using hw) | (simpa [hle0,truth,Value.empty] using hle) | (simpa [hz0,truth,Value.empty] using hzero) | (simpa [hda,truth,Value.empty] using hdle) | exact True.intro | apply And.intro
       · rfl
       · simp [seq,emit,cons,outArgs,fixed,app,nil,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
         omega
     · refine ⟨no,Or.inl rfl,plainPairDef,plainPairBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
       apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
       · simp [plainPairBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,app,nil,o,pairOracle,rowV,lengthEvent,hzl,len_tariff,hle0,hz0,hda] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok,len_tariff]
         repeat' first | exact leR _ | exact hlen | (simpa [rowV,truth,Value.empty] using heq) | (simpa [rowV,no,truth,Value.empty] using hw) | (simpa [hle0,truth,Value.empty] using hle) | (simpa [hz0,truth,Value.empty] using hzero) | (simpa [hda,truth,Value.empty] using hdle) | exact True.intro | apply And.intro
       · rfl
       · simp [seq,emit,cons,outArgs,fixed,app,nil,pairBill,plainWordBill,phaseWord,Common650.splitBill,Common650.scale,term13,sumB,u,qB,aB,gB,lB,eqBill,xorBill,cmpBill,Pair.le_def,Nat.add_mul]
         omega
#print axioms pair_call
end LoomE3.Code646
