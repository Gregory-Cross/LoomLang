import Main20
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
theorem mainPositiveCap (rows:List Nat)(n s t B:Nat)(o:Oracle)(ho:OracleOK program o)
 (hlen:rows.length=n)(hs:0<s)(ht:0<t)(p q r:Pair)(a b:Nat)
 (hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 1,p))
 (ha:o 6 [rowV rows,.nat n,.nat s,.nat 0,.nat (fullMask n),.nat 0,.nat 0]=some (.nat a,q))
 (hb:o 6 [rowV rows,.nat n,.nat t,.nat 0,.nat (fullMask n),.nat 0,.nat 1]=some (.nat b,r))
 (hB:3≤B)(hn:bits n≤B)(hns:n+1≤B)(hbs:bits s≤B)(hbt:bits t≤B)(hba:bits a≤B)(hbb:bits b≤B) :
 ∃ P, Call program 7 [mainInput rows n s t] (resultCase a b) P ∧ P≤mainBill B n+p+q+r := by
 have hb0:bits 0≤B:=by rw [show bits 0=1 by decide];omega
 have hb1:bits 1≤B:=by rw [show bits 1=1 by decide];omega
 have hb2:bits 2≤B:=by rw [show bits 2=2 by decide];omega
 have hb3:bits 3≤B:=by rw [show bits 3=2 by decide];omega
 have hb4:bits 4≤B:=by rw [show bits 4=3 by decide];omega
 have h4:=eq_cap hb4 hb4
 have hnn:=eq_cap hn hn
 have h0s:=eq_cap hb0 hbs
 have h0t:=eq_cap hb0 hbt
 have ha0:=eq_cap hba hb0
 have hb00:=eq_cap hbb hb0
 have h01:=compare_cap hb0 hb1
 have h11:=compare_cap hb1 hb1
 have h00:=eq_cap hb0 hb0
 have hshift:=shift1_cap (n:=n) (y:=n) (Nat.le_refl n)
 have hbitshift:bits (1<<<n)≤B:=by rw [shl_width];simp [show bits 1=1 by decide];omega
 have hsub:=sub_cap hbitshift hb1
 have hsuba:=sub_cap hba hb1
 have hsubb:=sub_cap hbb hb1
 have hcasA:bits (a-1)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hba
 have hcasB:bits (b-1)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hbb
 have hh : ∃ P, eval (mainOracle o) [mainInput rows n s t] 256 mainBody = some (resultCase a b,P) ∧ P≤mainBill B n+p+q+r := by
   simp [rowV,fullMask] at hval ha hb
   by_cases hz:a=0
   · by_cases hy:b=0 <;> simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval,fullMask,ha,hb,hz,hy,resultCase] <;> simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet,qCase,caseQuote,Value.h] at * <;> omega
   · simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval,fullMask,ha,hb,hz,resultCase]
     simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet,qCase,caseQuote,Value.h] at *
     omega
 obtain ⟨P,h,hp⟩:=hh
 exact ⟨P,⟨mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩,hp⟩
theorem mainInvalidRowsCap (rows:List Nat)(n s t B:Nat)(o:Oracle)(ho:OracleOK program o)
 (hlen:rows.length=n)(hs:0<s)(ht:0<t)(p:Pair)
 (hval:o 5 [rowV rows,.nat n,.nat 0]=some (.nat 0,p))
 (hB:3≤B)(hn:bits n≤B)(hbs:bits s≤B)(hbt:bits t≤B) :
 ∃ P, Call program 7 [mainInput rows n s t] (.case ⟨"truth",2⟩ 0 (.tuple [])) P ∧ P≤mainBill B n+p := by
 have hb0:bits 0≤B:=by rw [show bits 0=1 by decide];omega
 have hb1:bits 1≤B:=by rw [show bits 1=1 by decide];omega
 have hb2:bits 2≤B:=by rw [show bits 2=2 by decide];omega
 have hb3:bits 3≤B:=by rw [show bits 3=2 by decide];omega
 have hb4:bits 4≤B:=by rw [show bits 4=3 by decide];omega
 have h4:=eq_cap hb4 hb4
 have hnn:=eq_cap hn hn
 have h0s:=eq_cap hb0 hbs
 have h0t:=eq_cap hb0 hbt
 have h01:=compare_cap hb0 hb1
 have h11:=compare_cap hb1 hb1
 have h00:=eq_cap hb0 hb0
 have hh : ∃ P, eval (mainOracle o) [mainInput rows n s t] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),P) ∧ P≤mainBill B n+p := by
   simp [rowV] at hval
   simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hs,ht,hval]
   simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet,qCase,caseQuote,Value.h] at *
   omega
 obtain ⟨P,h,hp⟩:=hh
 exact ⟨P,⟨mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok ho) _ 256 _ _ _ h⟩,hp⟩
#print axioms mainPositiveCap
#print axioms mainInvalidRowsCap
end LoomE4.Ramsey668
