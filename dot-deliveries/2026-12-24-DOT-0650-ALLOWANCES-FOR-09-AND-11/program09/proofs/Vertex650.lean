import Scalar650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 40000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def vertexBill (B:Nat):Pair:=scale 9 U+scale 2 (scalarBill B)
def natokBill (B:Nat):Pair:=scale 3 U+scalarBill B
theorem vertex_call {B x n:Nat}(hx:bits x≤B)(hn:bits n≤B)(hB:1≤B):
 BCall program 23 [.nat x,.nat n] (flag (decide (1≤x ∧ x≤n))) (vertexBill B):=by
 have h1:bits 1≤B:=hB
 have hleft:=le_call h1 hx
 have hright:=le_call hx hn
 apply from_call (e:=vertexBody) rfl
 by_cases h:1≤x <;> by_cases h':x≤n
 all_goals
  apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=40)
  · simp [vertexBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,h,h'] <;> rfl
  · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
    repeat' first | exact leR _ | (simpa [flag,yes,no,truth,Value.empty,h,h'] using hleft) | (simpa [flag,yes,no,truth,Value.empty,h,h'] using hright) | exact True.intro | apply And.intro
  · simp [flag,h,h',truth,Value.empty,yes,no] <;> rfl
  · simp [seq,emit,cons,outArgs,fixed,app,nil,vertexBill,scalarBill,scale,U,Q,Pair.le_def] <;> omega
theorem natok_call {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 17 [.nat x] yes (natokBill B):=by
 have h0:bits 0≤B:=hB
 have h:=le_call h0 hx
 apply from_call (e:=natokBody) rfl
 apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=30)
 · simp [natokBody,eval,args,oracleScalar,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff] <;> rfl
 · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
   repeat' first | exact leR _ | (simpa [flag,yes,no,truth,Value.empty] using h) | exact True.intro | apply And.intro
 · rfl
 · simp [seq,emit,cons,outArgs,fixed,app,nil,natokBill,scalarBill,scale,U,Q,Pair.le_def] <;> omega
#print axioms vertex_call
#print axioms natok_call
end LoomE3.Walk650
