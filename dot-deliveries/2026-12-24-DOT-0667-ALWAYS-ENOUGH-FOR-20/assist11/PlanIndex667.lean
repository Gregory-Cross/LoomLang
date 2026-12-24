import PlanScalar667
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def oneOracle (f:Nat)(v:Value)(B:Nat):Oracle:=fun j _=>if f=j then some (v,P B 4) else none
theorem natok_call {B a:Nat}(hB:1≤B)(ha:bits a≤B):
 BCall program 22 [.nat a] yes (P B 7):=by
 have hz:bits 0≤B:=by simp [bits];omega
 have hl:=le_call hB hz ha
 simp [flag,yes,truth,Value.empty] at hl
 apply from_call (e:=natokBody) rfl
 apply from_eval (t:=tariff B) (o:=oneOracle 20 yes B) (fuel:=30)
 · simp [natokBody,eval,args,fixed,app,nil,cons,tariff,oneOracle] <;>rfl
 · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨lit_cap _,loc_cap _,call_cap _,hl,trivial⟩
 · rfl
 · simp [P,times,Pair.le_def,Nat.mul_succ] <;>omega
theorem nextIndex_call {B i n:Nat}(hB:1≤B)(hi:bits i≤B)(hn:bits n≤B)(hinc:bits (i+1)≤B):
 BCall program 23 [.nat i,.nat n] (.nat (if i+1=n then 0 else i+1)) (P B 12):=by
 have h1:bits 1≤B:=by change 1≤B;exact hB
 have hadd:=adds (B:=B) hi h1 (show bits (i+1)≤B+1 by omega)
 have he:=eq_call hB hinc hn
 apply from_call (e:=nextIndexBody) rfl
 by_cases hh:i+1=n
 all_goals
  apply from_eval (t:=tariff B) (o:=oneOracle 9 (flag (decide (i+1=n))) B) (fuel:=40)
  · simp [nextIndexBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,seq,app,nil,tariff,oneOracle,hh] <;>rfl
  · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
    simp [flag,yes,no,truth,Value.empty,hh] at he
    repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact hadd | exact he | trivial | constructor
  · simp [hh]
  · simp [P,times,Pair.le_def,Nat.mul_succ] <;>omega
#print axioms natok_call
#print axioms nextIndex_call
end LoomE3.Plan667
