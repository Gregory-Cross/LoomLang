import PlanScalar667
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def edgeV (e:Nat×Nat):Value:=.tuple [.nat e.1,.nat e.2]
def graphV (G:List (Nat×Nat)):Value:=.tuple (G.map edgeV)
def compareOracle (B:Nat):Oracle:=fun f vs=> match vs with
 | [.nat x,.nat y] => if f=9 then some (flag (decide (x=y)),P B 4)
                       else if f=21 then some (flag (decide (x<y)),P B 4) else none
 | _=>none
theorem edge_call {B n a b:Nat}(hB:bits 2≤B)(ha:bits a≤B)(hb:bits b≤B)(hn:bits n≤B):
 BCall program 7 [edgeV (a,b),.nat n] (flag (decide (a<n ∧ b<n))) (P B 27):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have he:=eq_call h1 hB hB
 have hleft:=lt_call h1 ha hn
 have hright:=lt_call h1 hb hn
 have hlen:=nat_length (vs:=[Value.nat a,Value.nat b]) (B:=B) (by simpa using hB)
 have hg0:bits 0≤B:=Nat.le_trans (bits_mono (by omega : 0≤2)) hB
 have hg1:bits 1≤B:=Nat.le_trans (bits_mono (by omega : 1≤2)) hB
 have hget0:(.known .getInside (2+bits 0) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
 have hget1:(.known .getInside (2+bits 1) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
 apply from_call (e:=edgeValidBody) rfl
 by_cases hA:a<n <;>by_cases hD:b<n
 all_goals
  apply from_eval (t:=tariff B) (o:=compareOracle B) (fuel:=40)
  · simp [edgeValidBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,no,yes,flag,compareOracle,getEvent,lengthEvent,edgeV,fixed,emit,cons,outArgs,seq,app,nil,tariff,hA,hD] <;>rfl
  · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
    simp [edgeV,flag,hA,hD,yes,no,truth,Value.empty] at he hleft hright
    repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact hlen | exact hget0 | exact hget1 | exact he | exact hleft | exact hright | trivial | constructor
  · simp [flag,hA,hD,yes,no,truth,Value.empty]
  · simp [P,times,Pair.le_def,Nat.mul_succ] <;> omega
#print axioms edge_call
end LoomE3.Plan667
