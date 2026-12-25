import Shelf4.Pell.Input
/-
The loop of program 10, turn by turn.
-/
namespace LoomE4.ShelfPell
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 5000000
set_option linter.unusedSimpArgs false
theorem guardEq {α:Type} (x y:Nat) (v n:α) :
 (if x<y then n else if x=y then v else n) = (if x=y then v else n) := by
 by_cases h:x=y <;> by_cases hlt:x<y <;> simp [h,hlt] <;> omega
theorem guardLe {α:Type} (x y:Nat) (v n:α) :
 (if x<y then v else if x=y then v else n) = (if x≤y then v else n) := by
 by_cases h:x=y <;> by_cases hlt:x<y <;> simp [h,hlt,show x≤y ↔ x<y ∨ x=y by omega] <;> omega
theorem guardGt {α:Type} (x y:Nat) (v n:α) :
 (if x<y then n else if x=y then n else v) = (if y<x then v else n) := by
 by_cases h:x=y <;> by_cases hlt:x<y <;> simp [h,hlt,show y<x ↔ ¬x<y ∧ x≠y by omega] <;> omega
theorem guardLt {α:Type} (x y:Nat) (v n:α) :
 (if x<y then v else if x=y then n else n) = (if x<y then v else n) := by simp
theorem guardAnd {α:Type} (p q:Prop) [Decidable p] [Decidable q] (v n:α) :
 (if p then (if q then v else n) else n)=(if p∧q then v else n) := by
 by_cases hp:p <;> by_cases hq:q <;> simp [hp,hq]
theorem guardZero {α:Type} (x:Nat) (v n:α) :
 (if x=0 then n else v)=(if 0<x then v else n) := by
 by_cases h:x=0 <;> simp [h, show 0<x ↔ x≠0 by omega]
theorem guardOne {α:Type} (x:Nat) (v n:α) :
 (if x≤1 then n else v)=(if 1<x then v else n) := by
 by_cases h:x≤1 <;> simp [h, show 1<x ↔ ¬x≤1 by omega]
theorem loop_typed (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y m z a:Nat)
    (hr:per[i]?=some (pv (m,z,a))) :
    program.value 4 (loopArgs d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y) =
      loopStepValue d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y m z a := by
  have hh:(getEvent (.tuple per) (.nat i)).2 = pv (m,z,a) := by simp [get_nat,hr]
  rw [PellGenerated.loop_value,PellGenerated.body_loop]
  simp only [loopArgs]
  simp (config := {maxSteps:=1000000}) (disch := decide) only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,ev_test,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  simp only [hh,pv,len_tuple,eqtag_nat,isnat_value,natFlag,ev_cas,ev_lit,Option.bind_some,cmp_nat,add_nat,sub_nat,get_first,get_second,get_nat,mul_value]
  try simp only [List.length_cons,List.length_nil,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,Nat.reduceAdd,Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,Option.bind_some,add_nat,sub_nat,mul_value,cmp_nat,ev_cas,ev_lit,natFlag,isnat_value]
  try simp only [List.length_cons,List.length_nil,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,Nat.reduceAdd,Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,Option.bind_some,add_nat,sub_nat,mul_value,cmp_nat,ev_cas,ev_lit,natFlag,isnat_value]
  try simp only [List.length_cons,List.length_nil,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,Nat.reduceAdd,Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,Option.bind_some,add_nat,sub_nat,mul_value,cmp_nat,ev_cas,ev_lit,natFlag,isnat_value]
  try simp only [List.length_cons,List.length_nil,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,Nat.reduceAdd,Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,Option.bind_some,add_nat,sub_nat,mul_value,cmp_nat,ev_cas,ev_lit,natFlag,isnat_value]
  try simp only [List.length_cons,List.length_nil,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,Nat.reduceAdd,Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,Option.bind_some,add_nat,sub_nat,mul_value,cmp_nat,ev_cas,ev_lit,natFlag,isnat_value]
  have hi:i<per.length:=List.getElem?_eq_some_iff.mp hr |>.1
  unfold loopStepValue rowCheck loopArgs
  simp only [←Nat.two_mul]
  simp only [ite_self,guardEq,guardLe,guardGt,guardLt,Nat.not_lt_zero,ite_false]
  simp only [guardAnd,guardZero,guardOne]
  split <;> simp_all [no,truth,Value.empty]
end LoomE4.ShelfPell
