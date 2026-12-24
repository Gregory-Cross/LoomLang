import Arrays650
import WalkLoop650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def EdgeOK (n M:Nat)(e:Edges.Edge):Prop:=1≤e.u ∧ e.u≤n ∧ 1≤e.v ∧ e.v≤n ∧ e.a≤M ∧ e.b≤M ∧ (e.a=0∨e.b=0)
def GraphOK (n M:Nat)(G:List Edges.Edge):Prop:=∀ e∈G,EdgeOK n M e
theorem edgeCap_of_ok {n M:Nat}{e:Edges.Edge}(h:EdgeOK n M e):EdgeCap n M e:=⟨h.2.1,h.2.2.2.1,h.2.2.2.2.1,h.2.2.2.2.2.1⟩
def edgeValidBill (B:Nat):Pair:=bill B 19 0 0 0 3 1 0 0+scalarBill B+scale 2 (vertexBill B)+signedBill B
theorem edgeValid_call (B n M:Nat)(e:Edges.Edge)(he:EdgeOK n M e)(hn:bits n≤B)(hM:bits M≤B)(hB:bits 6≤B):
 BCall program 4 [evv e,.nat n] yes (edgeValidBill B):=by
 obtain ⟨hu1,hu,hv1,hv,ha,hb,hz⟩:=he
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have hb0:bits 0≤B:=hb1
 have hb2:=hsmall (by decide : 2≤6) hB
 have hb3:=hsmall (by decide : 3≤6) hB
 have hU:=vertex_call (hsmall hu hn) hn hb1
 have hV:=vertex_call (hsmall hv hn) hn hb1
 have hsg:=signed_call (hsmall ha hM) (hsmall hb hM) hB
 have heq:=eq_call hb3 hb3
 let o:Oracle:=fun f vs=>if f=23 then some (yes,vertexBill B) else if f=22 then some (yes,signedBill B) else oracleScalar B f vs
 apply from_call (e:=edgeValidBody) rfl
 apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
 · simp [edgeValidBody,eval,args,oracleScalar,o,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,len_tariff,evv,pv,lengthEvent,getEvent,get_tariff] <;> rfl
 · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
   repeat' first | exact leR _ | exact len_bound hb3 | exact get_inside_bound hb0 | exact get_inside_bound hb1 | exact get_inside_bound hb2 | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [flag,yes,no,truth,Value.empty,hu1,hu] using hU) | (simpa [flag,yes,no,truth,Value.empty,hv1,hv] using hV) | (simpa [flag,yes,no,truth,Value.empty,pv,hz] using hsg) | exact True.intro | apply And.intro
 · rfl
 · simp [seq,emit,cons,outArgs,fixed,app,nil,edgeValidBill,bill,scalarBill,signedBill,vertexBill,natokBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega

def edgesValidStep (B:Nat):Pair:=bill B 15 1 1 0 1 0 0 0+edgeValidBill B
def edgesValidBill (B k:Nat):Pair:=splitBill k (edgesValidStep B) (arrEnd B)
theorem edgesValid_call (B n M i:Nat)(G:List Edges.Edge)(hG:GraphOK n M G)(hi:i≤G.length)(hm:bits G.length≤B)(hn:bits n≤B)(hM:bits M≤B)(hB:bits 6≤B):
 BCall program 7 [gv G,.nat n,.nat G.length,.nat i] yes (edgesValidBill B (G.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 induction hh:G.length-i generalizing i with
 | zero=>
   have he:i=G.length:=by omega
   subst i
   apply from_call (e:=edgesValidBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=50)
   · simp [edgesValidBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmp_bound hm hm,leR _,trivial⟩
   · rfl
   · simp [edgesValidBill,split_zero,arrEnd,bill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<G.length:=by omega
   have hk:G.length-(i+1)=k:=by omega
   have hcur:bits i≤B:=hsmall hi hm
   have hnext:bits (i+1)≤B:=hsmall (by omega) hm
   let e:=atE G i
   have he:=hG e (atE_mem G i hlt)
   have hcall:=edgeValid_call B n M e he hn hM hB
   have hg:getEvent (.tuple (G.map evv)) (.nat i)=(.known .getInside (2+bits i) 0,evv e):=getE G i hlt
   have hr:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f vs=>if f=4 then some (yes,edgeValidBill B) else if f=7 then some (yes,edgesValidBill B k) else oracleScalar B f vs
   apply from_call (e:=edgesValidBody) rfl
   apply from_eval (t:=tariff B) (o:=o) (fuel:=65)
   · simp [edgesValidBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,gv,oracleScalar,o,hlt] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact cmp_bound hcur hm | exact add_bound hcur hb1 hnext | exact get_inside_bound hcur | (simpa [yes,truth,Value.empty] using hcall) | (simpa [gv,yes,truth,Value.empty] using hr) | exact True.intro | apply And.intro
   · rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,edgesValidBill]
     rw [split_succ];simp [edgesValidStep,edgeValidBill,vertexBill,signedBill,natokBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms edgeValid_call
#print axioms edgesValid_call
end LoomE3.Walk650
