import WalkLoop650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
def boundedBill (B k:Nat):Pair:=bill B 14 0 0 0 0 1 0 0+scalarBill B+walkBill B k
theorem bounded_call (B n M lim start:Nat)(G:List Edges.Edge)(ids:List Nat)
 (hG:∀ e∈G,EdgeCap n M e)(hids:∀ x∈ids,bits x≤B)(hs:start≤n)
 (hn:bits n≤B)(hm:bits G.length≤B)(hl:bits ids.length≤B)(hM:bits M≤B)(hlim:bits lim≤B)(ha:bits (ids.length*M)≤B)(hB:bits 6≤B):
 ∃ v,WalkOut n (ids.length*M) (ids.length*M) v ∧
 BCall program 1 [gv G,.nat G.length,nv ids,.nat lim,.nat start] v (boundedBill B ids.length):=by
 have hle:=le_call hl hlim
 obtain ⟨v,hv,hwalk⟩:=walk_call B n M 0 start 0 0 G ids hG hids (Nat.zero_le _) hs hn hm hl hM (by simpa using ha) (by simpa using ha) hB
 let o:Oracle:=fun f vs=>if f=24 then some (v,walkBill B ids.length) else oracleScalar B f vs
 by_cases h:ids.length≤lim
 · refine ⟨v,by simpa using hv,?_⟩
   apply from_call (e:=boundedWalkBody) rfl
   apply from_eval (t:=tariff B) (o:=o) (fuel:=70)
   · simp [boundedWalkBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,nv,lengthEvent,len_tariff,o,h] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact len_bound hl | (simpa [flag,yes,no,truth,Value.empty,h] using hle) | (simpa [nv] using hwalk) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,boundedBill,bill,U,Q,A,S,J,L,T3,F,scalarBill,scale,Pair.le_def] <;> omega
 · refine ⟨no,Or.inl rfl,?_⟩
   apply from_call (e:=boundedWalkBody) rfl
   apply from_eval (t:=tariff B) (o:=o) (fuel:=70)
   · simp [boundedWalkBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,nv,lengthEvent,len_tariff,o,h] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact len_bound hl | (simpa [flag,yes,no,truth,Value.empty,h] using hle) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,boundedBill,bill,U,Q,A,S,J,L,T3,F,scalarBill,scale,Pair.le_def] <;> omega
#print axioms bounded_call
end LoomE3.Walk650
