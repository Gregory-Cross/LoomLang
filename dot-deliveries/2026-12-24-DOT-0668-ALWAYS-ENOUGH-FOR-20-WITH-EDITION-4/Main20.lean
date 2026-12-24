import Budget20
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
def mainInput (rows:List Nat)(n s t:Nat):Value := .tuple [.nat n,.nat s,.nat t,rowV rows]
def fullMask (n:Nat):Nat := (1<<<n)-1
def ValidAnswer (a:Nat):Value := if a=0 then .case ⟨"truth",2⟩ 0 (.tuple []) else .case ⟨"ramsey",3⟩ 0 (.tuple [])
-- The main-body syntactic execution depends only on these typed helper responses.
def mainOracle (o:Oracle):Oracle := fun f vs => if f<3 then baseOracle f vs else o f vs
theorem mainOracle_ok {o:Oracle}(ho:OracleOK program o):OracleOK program (mainOracle o) := by
 intro f vs v p h
 unfold mainOracle at h
 split at h
 · exact base_ok _ _ _ _ h
 · exact ho _ _ _ _ h
theorem main_early_bad (rows:List Nat)(n s t:Nat)(o:Oracle)(ho:OracleOK program o)
 (hlen:rows.length=n)(hs:s=0 ∨ t=0) :
 ∃ p, Call program 7 [mainInput rows n s t] (.case ⟨"truth",2⟩ 0 (.tuple [])) p := by
 rcases hs with hs|ht
 · subst s
   have hh : ∃ p, eval (mainOracle o) [mainInput rows n 0 t] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),p) := by
     simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h]
   obtain ⟨p,h⟩:=hh
   exact ⟨p,mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩
 · subst t
   by_cases hs:s=0
   · subst s
     have hh : ∃ p, eval (mainOracle o) [mainInput rows n 0 0] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),p) := by
       simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h]
     obtain ⟨p,h⟩:=hh
     exact ⟨p,mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩
   · have hsp:0<s:=Nat.pos_of_ne_zero hs
     have hh : ∃ p, eval (mainOracle o) [mainInput rows n s 0] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),p) := by
       simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hsp]
     obtain ⟨p,h⟩:=hh
     exact ⟨p,mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩
-- The exact callback interface: typed rows, helper answers and their actual prices.
theorem main_bad_rows (rows:List Nat)(n s t:Nat)(o:Oracle)(ho:OracleOK program o)
 (hlen:rows.length=n)(hs:0<s)(ht:0<t)(p:Pair)
 (hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 0,p)) :
 ∃ q, Call program 7 [mainInput rows n s t] (.case ⟨"truth",2⟩ 0 (.tuple [])) q := by
 have hh : ∃ q, eval (mainOracle o) [mainInput rows n s t] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),q) := by
   simp [rowV] at hval
   simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval]
 obtain ⟨q,h⟩:=hh
 exact ⟨q,mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩
def resultCase (a b:Nat):Value :=
 if a=0 then (if b=0 then .case ⟨"ramsey",3⟩ 0 (.tuple []) else .case ⟨"ramsey",3⟩ 2 (.nat (b-1)))
 else .case ⟨"ramsey",3⟩ 1 (.nat (a-1))
theorem main_search (rows:List Nat)(n s t:Nat)(o:Oracle)(ho:OracleOK program o)
 (hlen:rows.length=n)(hs:0<s)(ht:0<t)(p q r:Pair)(a b:Nat)
 (hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 1,p))
 (ha:o 6 [rowV rows,.nat n,.nat s,.nat 0,.nat (fullMask n),.nat 0,.nat 0]=some (.nat a,q))
 (hb:o 6 [rowV rows,.nat n,.nat t,.nat 0,.nat (fullMask n),.nat 0,.nat 1]=some (.nat b,r)) :
 ∃ P, Call program 7 [mainInput rows n s t] (resultCase a b) P := by
 have hh : ∃ P, eval (mainOracle o) [mainInput rows n s t] 256 mainBody = some (resultCase a b,P) := by
   simp [rowV, fullMask] at hval ha hb
   by_cases hz:a=0
   · by_cases hy:b=0 <;> simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval,fullMask,ha,hb,hz,hy,resultCase]
   · simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval,fullMask,ha,hb,hz,resultCase]
 obtain ⟨P,h⟩:=hh
 exact ⟨P,mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩
#print axioms main_early_bad
#print axioms main_bad_rows
#print axioms main_search
end LoomE4.Ramsey668
