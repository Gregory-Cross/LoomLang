import Vertex650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def EdgeCap (n M:Nat)(e:Edges.Edge):Prop:=e.u≤n ∧ e.v≤n ∧ e.a≤M ∧ e.b≤M
def WalkOut (n a b:Nat)(v:Value):Prop:=v=no ∨ ∃ c x y,c≤n ∧ x≤a ∧ y≤b ∧ v=.tuple [.nat c,.nat x,.nat y]
def walkStep (B:Nat):Pair:=bill B 37 1 3 1 7 0 0 0+vertexBill B+scalarBill B
def walkEnd (B:Nat):Pair:=bill B 5 1 0 0 0 0 1 0
def walkBill (B k:Nat):Pair:=splitBill k (walkStep B) (walkEnd B)
theorem atN_mem (xs:List Nat)(i:Nat)(hi:i<xs.length):atN xs i∈xs:=by
 unfold atN;rw [List.getElem?_eq_getElem hi];exact List.getElem_mem hi
theorem atE_mem (xs:List Edges.Edge)(i:Nat)(hi:i<xs.length):atE xs i∈xs:=by
 unfold atE;rw [List.getElem?_eq_getElem hi];exact List.getElem_mem hi
theorem hsmall {B x y:Nat}(h:x≤y)(hy:bits y≤B):bits x≤B:=Nat.le_trans (bits_mono h) hy
theorem tuple_tariff (B:Nat)(c a b:Nat)(s:Site):tariff B s (tupleQuote [.nat c,.nat a,.nat b])=T3 B:=rfl
theorem tuple3_bound {B c a b:Nat}(hc:bits c≤B)(ha:bits a≤B)(hb:bits b≤B):
 (tupleQuote [.nat c,.nat a,.nat b]).price≤T3 B:=by
 simp [tupleQuote,Value.h,Quote.price,Quote.known,T3,Pair.le_def];omega
theorem walk_call (B n M i c a b:Nat)(G:List Edges.Edge)(ids:List Nat)
 (hG:∀ e∈G,EdgeCap n M e)(hids:∀ x∈ids,bits x≤B)
 (hi:i≤ids.length)(hc:c≤n)(hn:bits n≤B)(hm:bits G.length≤B)(hl:bits ids.length≤B)(hM:bits M≤B)
 (ha:bits (a+(ids.length-i)*M)≤B)(hb:bits (b+(ids.length-i)*M)≤B)(hB:bits 6≤B):
 ∃ v,WalkOut n (a+(ids.length-i)*M) (b+(ids.length-i)*M) v ∧
 BCall program 24 [gv G,.nat G.length,nv ids,.nat ids.length,.nat i,.nat c,.nat a,.nat b] v (walkBill B (ids.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have hb0:bits 0≤B:=hb1
 have hb2:bits 2≤B:=hsmall (by decide : 2≤6) hB
 have hca:bits c≤B:=hsmall hc hn
 have haa:bits a≤B:=hsmall (Nat.le_add_right _ _) ha
 have hbb:bits b≤B:=hsmall (Nat.le_add_right _ _) hb
 induction hh:ids.length-i generalizing i c a b with
 | zero=>
   have he:i=ids.length:=by omega
   subst i
   refine ⟨.tuple [.nat c,.nat a,.nat b],Or.inr ⟨c,a,b,hc,by simp,by simp,rfl⟩,?_⟩
   apply from_call (e:=walkBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=80)
   · simp [walkBody,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,nil,cmp_tariff,loc_tariff,tuple_tariff] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact cmp_bound hl hl | exact tuple3_bound hca haa hbb | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,walkBill,split_zero,walkEnd,bill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<ids.length:=by omega
   have hk:ids.length-(i+1)=k:=by omega
   have hwi:bits i≤B:=hsmall hi hl
   have hnext:bits (i+1)≤B:=hsmall (by omega) hl
   let j:=atN ids i
   have hj:bits j≤B:=hids j (atN_mem ids i hlt)
   have hv:=vertex_call hj hm hb1
   have hjval:ids[i]=j:=by simp [j,atN,List.getElem?_eq_getElem hlt]
   have hget:getEvent (.tuple (ids.map Value.nat)) (.nat i)=(.known .getInside (2+bits i) 0,.nat j):=getN ids i hlt
   by_cases hgood:1≤j ∧ j≤G.length
   · have hji:j-1<G.length:=by omega
     let e:=atE G (j-1)
     have heval:G[j-1]=e:=by simp [e,atE,List.getElem?_eq_getElem hji]
     have hEraw:G[j-1]?=some e:=by rw [List.getElem?_eq_getElem hji,heval]
     have he:=hG e (atE_mem G (j-1) hji)
     obtain ⟨heu,hev,hea,heb⟩:=he
     have hju:bits e.u≤B:=hsmall heu hn
     have hjv:bits e.v≤B:=hsmall hev hn
     have hjiB:bits (j-1)≤B:=hsmall (Nat.sub_le _ _) hj
     have hgetE:getEvent (.tuple (G.map evv)) (.nat (j-1))=(.known .getInside (2+bits (j-1)) 0,evv e):=getE G (j-1) hji
     have hEq:=eq_call hju hca
     let o:Oracle:=fun f vs=>if f=23 then some (flag (decide (1≤j∧j≤G.length)),vertexBill B) else oracleScalar B f vs
     by_cases hSource:e.u=c
     · have hA:a+e.a+(ids.length-(i+1))*M≤a+(ids.length-i)*M:=by rw [hh,hk,Nat.succ_mul];omega
       have hB':b+e.b+(ids.length-(i+1))*M≤b+(ids.length-i)*M:=by rw [hh,hk,Nat.succ_mul];omega
       have ha':bits (a+e.a+(ids.length-(i+1))*M)≤B:=hsmall hA ha
       have hb':bits (b+e.b+(ids.length-(i+1))*M)≤B:=hsmall hB' hb
       have had:bits (a+e.a)≤B:=hsmall (Nat.le_add_right _ _) ha'
       have hbd:bits (b+e.b)≤B:=hsmall (Nat.le_add_right _ _) hb'
       obtain ⟨v,hvout,hr⟩:=ih (i+1) e.v (a+e.a) (b+e.b) (by omega) hev ha' hb' hjv had hbd hk
       have hwout:WalkOut n (a+(k+1)*M) (b+(k+1)*M) v:=by
         rcases hvout with h|⟨c',x,y,hc',hx,hy,hv'⟩
         · exact Or.inl h
         · refine Or.inr ⟨c',x,y,hc',?_,?_,hv'⟩
           · rw [hh,hk] at hA;exact Nat.le_trans hx hA
           · rw [hh,hk] at hB';exact Nat.le_trans hy hB'
       let o':Oracle:=fun f vs=>if f=24 then some (v,walkBill B k) else o f vs
       refine ⟨v,hwout,?_⟩
       apply from_call (e:=walkBody) rfl
       apply from_eval (t:=tariff B) (o:=o') (fuel:=100)
       · simp [walkBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,sub_tariff,get_tariff,hget,hgetE,nv,gv,evv,pv,getEvent,hjval,hEraw,heval,List.getElem?_eq_getElem hji,o',o,oracleScalar,hlt,hgood,hSource] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
         repeat' first | exact leR _ | exact cmp_bound hwi hl | exact add_bound hwi hb1 hnext | exact sub_bound hj hb1 | exact get_inside_bound hwi | exact get_inside_bound hjiB | exact get_inside_bound hb0 | exact get_inside_bound hb1 | exact get_inside_bound hb2 | exact add_bound haa (hsmall hea hM) had | exact add_bound hbb (hsmall heb hM) hbd | (simpa [flag,yes,no,truth,Value.empty,hgood] using hv) | (simpa [flag,yes,no,truth,Value.empty,hSource] using hEq) | (simpa [gv,nv] using hr) | exact True.intro | apply And.intro
       · rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,walkBill]
         rw [split_succ]
         simp [walkStep,bill,scale,U,Q,A,S,J,L,T3,F,vertexBill,scalarBill,Pair.le_def] <;> omega
     · refine ⟨no,Or.inl rfl,?_⟩
       apply from_call (e:=walkBody) rfl
       apply from_eval (t:=tariff B) (o:=o) (fuel:=100)
       · simp [walkBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,sub_tariff,get_tariff,hget,hgetE,nv,gv,evv,pv,getEvent,hjval,hEraw,heval,List.getElem?_eq_getElem hji,o,oracleScalar,hlt,hgood,hSource] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
         repeat' first | exact leR _ | exact cmp_bound hwi hl | exact sub_bound hj hb1 | exact get_inside_bound hwi | exact get_inside_bound hjiB | exact get_inside_bound hb0 | (simpa [flag,yes,no,truth,Value.empty,hgood] using hv) | (simpa [flag,yes,no,truth,Value.empty,hSource] using hEq) | exact True.intro | apply And.intro
       · rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,walkBill]
         rw [split_succ]
         simp [walkStep,bill,scale,U,Q,A,S,J,L,T3,F,vertexBill,scalarBill,Pair.le_def] <;> omega
   · let o:Oracle:=fun f vs=>if f=23 then some (flag (decide (1≤j∧j≤G.length)),vertexBill B) else oracleScalar B f vs
     refine ⟨no,Or.inl rfl,?_⟩
     apply from_call (e:=walkBody) rfl
     apply from_eval (t:=tariff B) (o:=o) (fuel:=80)
     · simp [walkBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,seq,nil,app,cmp_tariff,loc_tariff,lit_tariff,call_tariff,get_tariff,hget,nv,gv,o,oracleScalar,hlt,hgood] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact cmp_bound hwi hl | exact get_inside_bound hwi | (simpa [flag,yes,no,truth,Value.empty,hgood] using hv) | exact True.intro | apply And.intro
     · rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,walkBill]
       rw [split_succ]
       simp [walkStep,bill,scale,U,Q,A,S,J,L,T3,F,vertexBill,scalarBill,Pair.le_def] <;> omega
#print axioms walk_call
end LoomE3.Walk650
