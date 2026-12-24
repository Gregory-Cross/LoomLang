import EdgePred650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def EndpointOK (n M:Nat)(e:Edges.Edge):Prop:=1≤e.u ∧ e.u≤n ∧ 1≤e.v ∧ e.v≤n ∧ e.a≤M ∧ e.b≤M

def forwardStep (B:Nat):Pair:=bill B 17 1 1 0 3 0 0 0+forwardBill B
def edgeEnd (B:Nat):Pair:=bill B 3 1 0 0 0 0 0 0
def edgesForwardBill (B k:Nat):Pair:=splitBill k (forwardStep B) (edgeEnd B)


theorem edgesForward_call (B n M i:Nat)(G:List Edges.Edge)(S:List Nat)
 (hG:∀ e∈G,EndpointOK n M e)(hs:S.length=n)(hS:∀ x∈S,bits x≤B)
 (hi:i≤G.length)(hm:bits G.length≤B)(hn:bits n≤B)(hM:bits (3*M)≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 6 [gv G,.nat G.length,.nat i,nv S] w (edgesForwardBill B (G.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 induction hh:G.length-i generalizing i with
 | zero =>
   have he:i=G.length:=by omega
   subst i
   refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=edgesForwardBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=50)
   · simp [edgesForwardBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmp_bound hm hm,leR _,trivial⟩
   · rfl
   · simp [edgesForwardBill,split_zero,edgeEnd,bill,scale,U,Q,A,LoomE3.Walk650.S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<G.length:=by omega
   have hk:G.length-(i+1)=k:=by omega
   have hcur:bits i≤B:=hsmall hi hm
   have hnext:bits (i+1)≤B:=hsmall (by omega) hm
   let e:=atE G i
   have he:=hG e (atE_mem G i hlt)
   obtain ⟨w,hw,hcall⟩:=forward_call B n e.u e.v S hs hS he.1 he.2.1 he.2.2.1 he.2.2.2.1 hn hB
   have hg:getEvent (.tuple (G.map evv)) (.nat i)=(.known .getInside (2+bits i) 0,evv e):=getE G i hlt
   obtain ⟨v,hv,hr⟩:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f vs=>if f=11 then some (w,forwardBill B) else if f=6 then some (v,edgesForwardBill B k) else oracleScalar B f vs
   rcases hw with hw|hw <;> first
    | (have hyes : w=yes := hw; refine ⟨v,hv,?_⟩)
    | refine ⟨no,Or.inr rfl,?_⟩
   all_goals
    apply from_call (e:=edgesForwardBody) rfl
    apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
    · simp [edgesForwardBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,gv,evv,pv,getEvent,nv,oracleScalar,o,hlt,hw] <;> rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
      repeat' first | exact leR _ | exact cmp_bound hcur hm | exact add_bound hcur hb1 hnext | exact get_inside_bound hcur | exact get_inside_bound hb1 | (simpa [yes,no,truth,Value.empty,hw,nv,evv,pv,e,atE,List.getElem?_eq_getElem hlt] using hcall) | (simpa [gv,nv,pvs] using hr) | exact True.intro | apply And.intro
    · rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,edgesForwardBill]
      rw [split_succ];simp [forwardStep,forwardBill,backwardBill,ineqBill,bill,scalarBill,scale,U,Q,A,LoomE3.Walk650.S,J,L,T3,F,Pair.le_def] <;> omega

#print axioms edgesForward_call
end LoomE3.Walk650
