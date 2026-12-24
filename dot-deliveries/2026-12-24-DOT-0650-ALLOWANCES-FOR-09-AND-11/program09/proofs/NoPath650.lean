import Arrays650
import WalkLoop650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def noPathVal : Value:=.case ⟨"no-path",1⟩ 0 .empty
def noPathBill (B n:Nat)(edge:Pair):Pair:=bill B 29 0 0 2 3 1 0 0+scale 3 (scalarBill B)+maskBill B n+edge
theorem noPath_call (B n s t:Nat)(G:List Edges.Edge)(xs:List Nat)(hxs:∀ x∈xs,bits x≤B)(hl:xs.length=n)
 (hs1:1≤s)(hs:s≤n)(ht1:1≤t)(ht:t≤n)(hn:bits n≤B)(hB:bits 6≤B)
 (ev:Value)(edge:Pair)(hEv:boolOut ev)(hEdge:BCall program 6 [gv G,.nat G.length,.nat 0,nv xs] ev edge):
 ∃ v,BCall program 19 [gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple [.nat 1,nv xs]] v (noPathBill B n edge):=by
 have h0:bits 0≤B:=hsmall (by decide : 0≤6) hB
 have h1:bits 1≤B:=hsmall (by decide : 1≤6) hB
 have h2:bits 2≤B:=hsmall (by decide : 2≤6) hB
 have hsB:bits s≤B:=hsmall hs hn
 have htB:bits t≤B:=hsmall ht hn
 have hsi:s-1<xs.length:=by omega
 have hti:t-1<xs.length:=by omega
 have hsiB:bits (s-1)≤B:=hsmall (Nat.sub_le _ _) hsB
 have htiB:bits (t-1)≤B:=hsmall (Nat.sub_le _ _) htB
 have hgetS:getEvent (.tuple (xs.map Value.nat)) (.nat (s-1))=(.known .getInside (2+bits (s-1)) 0,.nat (atN xs (s-1))):=getN xs _ hsi
 have hgetT:getEvent (.tuple (xs.map Value.nat)) (.nat (t-1))=(.known .getInside (2+bits (t-1)) 0,.nat (atN xs (t-1))):=getN xs _ hti
 have hsRaw:xs[s-1]?=some (atN xs (s-1)):=by simp [atN,List.getElem?_eq_getElem hsi]
 have htRaw:xs[t-1]?=some (atN xs (t-1)):=by simp [atN,List.getElem?_eq_getElem hti]
 have hsV:=hxs _ (atN_mem xs _ hsi)
 have htV:=hxs _ (atN_mem xs _ hti)
 have heq:=eq_call h2 h2
 have hsEq:=eq_call hsV h1
 have htEq:=eq_call htV h0
 obtain ⟨r,hr,hm⟩:=mask_call B n xs hl hxs hn hB
 let o:Oracle:=fun f vs=>if f=15 then some (r,maskBill B n) else if f=6 then some (ev,edge) else oracleScalar B f vs
 rcases hr with h|h
 · subst r
   by_cases hS:atN xs (s-1)=1
   · by_cases hT:atN xs (t-1)=0
     · rcases hEv with h|h
       · subst ev
         refine ⟨noPathVal,?_⟩
         apply from_call (e:=noPathBody) rfl
         apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
         · simp [noPathBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,noPathVal,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,len_tariff,hgetS,hgetT,hsRaw,htRaw,nv,lengthEvent,oracleScalar,o,hS,hT,getEvent] <;> rfl
         · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
           repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | exact get_inside_bound hsiB | exact get_inside_bound htiB | exact sub_bound hsB h1 | exact sub_bound htB h1 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv,yes,truth,Value.empty] using hm) | (simpa [flag,yes,no,truth,Value.empty,hS] using hsEq) | (simpa [flag,yes,no,truth,Value.empty,hT] using htEq) | (simpa [nv,gv,yes,truth,Value.empty] using hEdge) | exact True.intro | apply And.intro
         · rfl
         · simp [seq,emit,cons,outArgs,fixed,app,nil,noPathBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
       · subst ev
         refine ⟨no,?_⟩
         apply from_call (e:=noPathBody) rfl
         apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
         · simp [noPathBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,noPathVal,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,len_tariff,hgetS,hgetT,hsRaw,htRaw,nv,lengthEvent,oracleScalar,o,hS,hT,getEvent] <;> rfl
         · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
           repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | exact get_inside_bound hsiB | exact get_inside_bound htiB | exact sub_bound hsB h1 | exact sub_bound htB h1 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv,yes,truth,Value.empty] using hm) | (simpa [flag,yes,no,truth,Value.empty,hS] using hsEq) | (simpa [flag,yes,no,truth,Value.empty,hT] using htEq) | (simpa [nv,gv,no,truth,Value.empty] using hEdge) | exact True.intro | apply And.intro
         · rfl
         · simp [seq,emit,cons,outArgs,fixed,app,nil,noPathBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
     · refine ⟨no,?_⟩
       apply from_call (e:=noPathBody) rfl
       apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
       · simp [noPathBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,noPathVal,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,len_tariff,hgetS,hgetT,hsRaw,htRaw,nv,lengthEvent,oracleScalar,o,hS,hT,getEvent] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
         repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | exact get_inside_bound hsiB | exact get_inside_bound htiB | exact sub_bound hsB h1 | exact sub_bound htB h1 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv,yes,truth,Value.empty] using hm) | (simpa [flag,yes,no,truth,Value.empty,hS] using hsEq) | (simpa [flag,yes,no,truth,Value.empty,hT] using htEq) | exact True.intro | apply And.intro
       · rfl
       · simp [seq,emit,cons,outArgs,fixed,app,nil,noPathBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
   · refine ⟨no,?_⟩
     apply from_call (e:=noPathBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
     · simp [noPathBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,noPathVal,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,len_tariff,hgetS,hgetT,hsRaw,htRaw,nv,lengthEvent,oracleScalar,o,hS,getEvent] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | exact get_inside_bound hsiB | exact sub_bound hsB h1 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv,yes,truth,Value.empty] using hm) | (simpa [flag,yes,no,truth,Value.empty,hS] using hsEq) | exact True.intro | apply And.intro
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,noPathBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 · subst r
   refine ⟨no,?_⟩
   apply from_call (e:=noPathBody) rfl
   apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
   · simp [noPathBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,noPathVal,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,len_tariff,hgetS,hgetT,hsRaw,htRaw,nv,lengthEvent,oracleScalar,o,getEvent] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [nv,no,truth,Value.empty] using hm) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,noPathBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms noPath_call
end LoomE3.Walk650
