import Source693
namespace Cover693
open LoomE4
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def cmpTag (x y:Nat):Nat:=if x<y then 0 else if x=y then 1 else 2

theorem tag0 {x y:Nat}:cmpTag x y=0↔x<y:=by
 unfold cmpTag
 by_cases h:x<y <;> by_cases h':x=y <;> simp [h,h']
theorem tag1 {x y:Nat}:cmpTag x y=1↔x=y:=by
 unfold cmpTag
 by_cases h:x<y <;> by_cases h':x=y <;> simp [h,h'] <;> omega
theorem tag2 {x y:Nat}:cmpTag x y=2↔y<x:=by
 unfold cmpTag
 by_cases h:x<y <;> by_cases h':x=y <;> simp [h,h'] <;> omega

theorem gate_order_eval {f s j} {subject succeed fail:Expr}{env:List Value}{x y:Nat}
 (h:ev program.value env subject=some (orderOf x y)):
 ev program.value env (gate f s order j subject succeed fail)=
   if cmpTag x y=j then ev program.value (.empty::env) succeed else ev program.value env fail:=by
 unfold gate
 simp only [ev,h,Option.bind_some,orderOf,cmpTag]
 by_cases hl:x<y
 · simp [hl,order,evArms,evElse,eq_comm,Value.empty]
 · by_cases he:x=y
   · simp [hl,he,order,evArms,evElse,eq_comm,Value.empty]
   · simp [hl,he,order,evArms,evElse,eq_comm,Value.empty]

def testL (a b M p r s:Nat):Check→Nat
 | .gt1|.ltA|.ltB=>p
 | .stepPos=>s
 | .firstLt=>r
 | .divides=>M%s
 | .atFirst=>modRec p r a b
 | .atStep=>modRec p s 0 1

def testR (a b M p r s:Nat):Check→Nat
 | .gt1=>1
 | .ltA=>a
 | .ltB=>b
 | .stepPos|.divides|.atFirst|.atStep=>0
 | .firstLt=>s

def testB (a b M p r s:Nat)(c:Check):Bool:=
 decide (cmpTag (testL a b M p r s c) (testR a b M p r s c)=tagOf c)

def env6 (a b M p r s:Nat):List Value:=[.nat a,.nat b,.nat M,.nat p,.nat r,.nat s]

theorem rowSubject_eval (a b M p r s:Nat)(pad:List Value)(c:Check)(n:String):
 ev program.value (pad++env6 a b M p r s) (rowSubject c pad.length n)=
  some (orderOf (testL a b M p r s c) (testR a b M p r s c)):=by
 have h0:(pad++env6 a b M p r s)[pad.length+0]?=some (.nat a):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 have h1:(pad++env6 a b M p r s)[pad.length+1]?=some (.nat b):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 have h2:(pad++env6 a b M p r s)[pad.length+2]?=some (.nat M):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 have h3:(pad++env6 a b M p r s)[pad.length+3]?=some (.nat p):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 have h4:(pad++env6 a b M p r s)[pad.length+4]?=some (.nat r):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 have h5:(pad++env6 a b M p r s)[pad.length+5]?=some (.nat s):=by rw [List.getElem?_append_right (by omega)];simp [env6]
 cases c <;> simp only [rowSubject,prim,loc,nat,ev,Option.bind_some,h0,h1,h2,h3,h4,h5,testL,testR,primEvent,rem,get,divmodOf,getEvent,call,evs,mod_value]
 all_goals try rfl

theorem rowExpr_eval (a b M p r s:Nat)(cs:List Check)(pad:List Value)(n:Nat):
 ev program.value (pad++env6 a b M p r s) (rowExpr cs pad.length n)=
  some (boolV (cs.all (testB a b M p r s))) :=by
 induction cs generalizing pad n with
 | nil=>rfl
 | cons c cs ih=>
   rw [rowExpr,gate_order_eval (rowSubject_eval a b M p r s pad c ("c"++toString n++"_"))]
   by_cases ht:cmpTag (testL a b M p r s c) (testR a b M p r s c)=tagOf c
   · simp only [ht,ite_true,List.all_cons,testB,decide_true,Bool.true_and]
     simpa only [List.cons_append,List.length_cons] using ih (.empty::pad) (n+1)
   · simp [ht,testB,litN,ev,boolV]

theorem checks_iff (a b M p r s:Nat):
 checks.all (testB a b M p r s)=rowB a b M ⟨p,r,s⟩:=by
 apply Bool.eq_iff_iff.mpr
 simp [checks,testB,testL,testR,tagOf,tag0,tag1,tag2,rowB,and_assoc]
theorem row_value (a b M p r s:Nat):
 program.value 1 (env6 a b M p r s)=some (boolV (rowB a b M ⟨p,r,s⟩)):=by
 rw [value_plain (e:=rowBody) rfl rfl]
 have h:=rowExpr_eval a b M p r s checks [] 0
 rw [checks_iff] at h
 exact h

#print axioms row_value
end Cover693
