import PellLocal
open LoomE3 Shelf10 Proof506 LoomE3.LocalEval PellLocal511
set_option maxRecDepth 100000
set_option maxHeartbeats 16000000
namespace Trial511
abbrev E (d a0 x y i mp dp ap p2 p1 q2 q1 odd : Nat) (rs : List Value) : List Value :=
 [.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]

theorem sample (d a0 x y i mp dp ap p2 p1 q2 q1 odd M Z A : Nat) (rs : List Value)
    (hrow : rs[i]?=some (.tuple [.nat M,.nat Z,.nat A])) (hm : M<a0) (hz:Z=0) :
    eval oracle 100 (E d a0 x y i mp dp ap p2 p1 q2 q1 odd rs) (root loopDef) = some (.value (.case truth 0 .empty)) := by
  simp (config := {maxSteps := 1000000}) (disch := omega) [root,loopDef,E,eval,values,oracle,analyse,findArm,primEvent,lengthEvent,getEvent,orderOf,order,truth,Value.empty,hrow,hz,hm]
end Trial511
