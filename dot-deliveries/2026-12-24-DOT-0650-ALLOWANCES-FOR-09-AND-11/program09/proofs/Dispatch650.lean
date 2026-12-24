import Graph650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def dispatchBill (B:Nat)(branch:Pair):Pair:=bill B 33 0 0 0 1 0 0 0+scale 3 (scalarBill B)+branch
def checkBill (B m:Nat)(branch:Pair):Pair:=bill B 43 0 0 0 5 2 0 0+scale 2 (scalarBill B)+scale 2 (vertexBill B)+natokBill B+edgesValidBill B m+dispatchBill B branch
def entryInput (n s t:Nat)(G:List Edges.Edge)(cert:Value):Value:=.tuple [.nat n,.nat s,.nat t,gv G,cert]
theorem dispatch_call (B n s t mode:Nat)(G:List Edges.Edge)(rest:List Value)(v:Value)(p:Pair)
 (hmode:mode≤2)(hB:bits 6≤B)
 (hc:BCall program (if mode=0 then 9 else if mode=1 then 19 else 18)
   [gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple (.nat mode::rest)] v p):
 BCall program 3 [gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple (.nat mode::rest)] v (dispatchBill B p):=by
 have hb0:bits 0≤B:=hsmall (by decide : 0≤6) hB
 have hb1:bits 1≤B:=hsmall (by decide : 1≤6) hB
 have hb2:bits 2≤B:=hsmall (by decide : 2≤6) hB
 have hbM:bits mode≤B:=hsmall hmode hb2
 have hle:=le_call hbM hb2
 have hEq0:=eq_call hbM hb0
 have hEq1:=eq_call hbM hb1
 let o:Oracle:=fun f vs=>if f=9 || f=19 || f=18 then some (v,p) else oracleScalar B f vs
 apply from_call (e:=dispatchBody) rfl
 by_cases h0:mode=0 <;> by_cases h1:mode=1
 all_goals try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
  · simp [dispatchBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,getEvent,o,hmode,h0,h1] <;> rfl
  · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
    repeat' first | exact leR _ | exact get_inside_bound hb0 | (simpa [flag,yes,no,truth,Value.empty,hmode,h0,h1] using hle) | (simpa [flag,yes,no,truth,Value.empty,h0,h1] using hEq0) | (simpa [flag,yes,no,truth,Value.empty,h0,h1] using hEq1) | (simpa [h0,h1] using hc) | exact True.intro | apply And.intro
  · rfl
  · simp [seq,emit,cons,outArgs,fixed,app,nil,dispatchBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega

theorem check_call (B n M s t:Nat)(G:List Edges.Edge)(cert:Value)(v:Value)(p:Pair)
 (hn1:1≤n)(hs1:1≤s)(hs:s≤n)(ht1:1≤t)(ht:t≤n)(hG:GraphOK n M G)
 (hn:bits n≤B)(hm:bits G.length≤B)(hM:bits M≤B)(hB:bits 6≤B)
 (hc:BCall program 3 [gv G,.nat n,.nat G.length,.nat s,.nat t,cert] v (dispatchBill B p)):
 BExpr program [entryInput n s t G cert] checkBody v (checkBill B G.length p):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have h0:bits 0≤B:=hb1
 have h1:bits 1≤B:=hb1
 have h2:bits 2≤B:=hsmall (by decide : 2≤6) hB
 have h3:bits 3≤B:=hsmall (by decide : 3≤6) hB
 have h4:bits 4≤B:=hsmall (by decide : 4≤6) hB
 have h5:bits 5≤B:=hsmall (by decide : 5≤6) hB
 have hS:=vertex_call (hsmall hs hn) hn hb1
 have hT:=vertex_call (hsmall ht hn) hn hb1
 have hle:=le_call h1 hn
 have heq:=eq_call h5 h5
 have hnat:=natok_call hm hb1
 have hgraph:=edgesValid_call B n M 0 G hG (Nat.zero_le _) hm hn hM hB
 let o:Oracle:=fun f vs=>if f=3 then some (v,dispatchBill B p) else if f=23 then some (yes,vertexBill B)
   else if f=17 then some (yes,natokBill B) else if f=7 then some (yes,edgesValidBill B G.length) else oracleScalar B f vs
 apply from_eval (t:=tariff B) (o:=o) (fuel:=125)
 · simp [checkBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,getEvent,lengthEvent,entryInput,gv,o,hn1] <;> rfl
 · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
   repeat' first | exact leR _ | exact get_inside_bound h0 | exact get_inside_bound h1 | exact get_inside_bound h2 | exact get_inside_bound h3 | exact get_inside_bound h4 | exact len_bound h5 | exact len_bound hm | (simpa [flag,yes,no,truth,Value.empty,hn1] using hle) | (simpa [flag,yes,no,truth,Value.empty] using heq) | (simpa [flag,yes,no,truth,Value.empty,hs1,hs] using hS) | (simpa [flag,yes,no,truth,Value.empty,ht1,ht] using hT) | (simpa [yes,truth,Value.empty] using hnat) | (simpa [gv,yes,truth,Value.empty] using hgraph) | (simpa [gv] using hc) | exact True.intro | apply And.intro
 · rfl
 · simp [seq,emit,cons,outArgs,fixed,app,nil,checkBill,dispatchBill,bill,scalarBill,vertexBill,natokBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms dispatch_call
#print axioms check_call
end LoomE3.Walk650
