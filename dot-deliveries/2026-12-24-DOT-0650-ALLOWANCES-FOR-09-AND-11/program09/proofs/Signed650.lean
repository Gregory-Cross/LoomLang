import Vertex650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 40000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
def signedBill (B:Nat):Pair:=bill B 21 0 0 0 2 1 0 0+scale 3 (scalarBill B)+scale 2 (natokBill B)
theorem signed_call {B a b:Nat}(ha:bits a≤B)(hb:bits b≤B)(hB:bits 6≤B):
 BCall program 22 [pv (a,b)] (flag (decide (a=0 ∨ b=0))) (signedBill B):=by
 have h1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have h0:bits 0≤B:=h1
 have h2:bits 2≤B:=Nat.le_trans (bits_mono (by decide : 2≤6)) hB
 have ha0:=eq_call ha h0
 have hb0:=eq_call hb h0
 have hnA:=natok_call ha h1
 have hnB:=natok_call hb h1
 have heq:=eq_call h2 h2
 let o:Oracle:=fun f vs=>if f=17 then some (yes,natokBill B) else oracleScalar B f vs
 apply from_call (e:=signedBody) rfl
 by_cases ha':a=0 <;> by_cases hb':b=0
 all_goals
  apply from_eval (t:=tariff B) (o:=o) (fuel:=80)
  · simp [signedBody,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,pv,lengthEvent,len_tariff,getEvent,get_tariff,o,ha',hb'] <;> rfl
  · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
    repeat' first | exact leR _ | exact len_bound h2 | exact get_inside_bound h0 | exact get_inside_bound h1 | (simpa [flag,yes,no,truth,Value.empty,ha',hb'] using heq) | (simpa [flag,yes,no,truth,Value.empty,ha',hb'] using ha0) | (simpa [flag,yes,no,truth,Value.empty,ha',hb'] using hb0) | (simpa [ha',yes,truth,Value.empty] using hnA) | (simpa [hb',yes,truth,Value.empty] using hnB) | exact True.intro | apply And.intro
  · simp [flag,ha',hb',truth,Value.empty,yes,no] <;> rfl
  · simp [seq,emit,cons,outArgs,fixed,app,nil,signedBill,bill,natokBill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms signed_call
end LoomE3.Walk650
