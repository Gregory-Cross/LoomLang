import Shelf.Walk.Price.Tariff
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
def scalarBill (B:Nat):Pair:=scale 5 U+Q B
def oracleScalar (B:Nat):Oracle:=fun f vs=>
 match vs with
 | [.nat x,.nat y]=>if f=8 then some (flag (decide (x=y)),scalarBill B)
   else if f=13 then some (flag (decide (x≤y)),scalarBill B)
   else if f=14 then some (flag (decide (x<y)),scalarBill B) else none
 | _=>if f=8 || f=13 || f=14 then some (.none,scalarBill B) else none
theorem eq_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 BCall program 8 [.nat x,.nat y] (flag (decide (x=y))) (scalarBill B):=by
 apply from_call (e:=eqBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> by_cases hle:x≤y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [eqBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,(by first | exact cmp_bound hx hy | exact cmp_bound hy hy | exact cmp_bound hx hx),leR _,trivial⟩
  · simp [flag,hlt,heq,hle,yes,no,truth,Value.empty] <;> rfl
  · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem le_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 BCall program 13 [.nat x,.nat y] (flag (decide (x≤y))) (scalarBill B):=by
 apply from_call (e:=leBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> by_cases hle:x≤y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [leBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,(by first | exact cmp_bound hx hy | exact cmp_bound hy hy | exact cmp_bound hx hx),leR _,trivial⟩
  · simp [flag,hlt,heq,hle,yes,no,truth,Value.empty] <;> rfl
  · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem lt_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 BCall program 14 [.nat x,.nat y] (flag (decide (x<y))) (scalarBill B):=by
 apply from_call (e:=ltBody) rfl
 by_cases hlt:x<y <;> by_cases heq:x=y <;> by_cases hle:x≤y <;> try omega
 all_goals
  apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
  · simp [ltBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff,hlt,heq] <;> rfl
  · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,(by first | exact cmp_bound hx hy | exact cmp_bound hy hy | exact cmp_bound hx hx),leR _,trivial⟩
  · simp [flag,hlt,heq,hle,yes,no,truth,Value.empty] <;> rfl
  · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem eq_none_left {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 8 [Value.none,.nat x] .none (scalarBill B):=by
 apply from_call (e:=eqBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [eqBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem eq_none_right {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 8 [.nat x,Value.none] .none (scalarBill B):=by
 apply from_call (e:=eqBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [eqBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem le_none_left {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 13 [Value.none,.nat x] .none (scalarBill B):=by
 apply from_call (e:=leBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [leBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem le_none_right {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 13 [.nat x,Value.none] .none (scalarBill B):=by
 apply from_call (e:=leBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [leBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem lt_none_left {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 14 [Value.none,.nat x] .none (scalarBill B):=by
 apply from_call (e:=ltBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [ltBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
theorem lt_none_right {B x:Nat}(hx:bits x≤B)(hB:1≤B):
 BCall program 14 [.nat x,Value.none] .none (scalarBill B):=by
 apply from_call (e:=ltBody) rfl
 apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=30)
 · simp [ltBody,eval,args,primEvent,analyse,findArm,order,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,seq,loc_tariff,wrongQuote,Value.h,tariff,localQuote,Quote.known,U] <;> rfl
 · simp [Ask.ok,Quote.price,Quote.known,wrongQuote,Value.h,Pair.le_def,Value.none,option,Q,U,localQuote,tariff] <;> omega
 · rfl
 · simp [scalarBill,U,Q,scale,Pair.le_def] <;> omega
end LoomE3.WalkAllowance
