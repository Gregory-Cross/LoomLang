import Main20
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
theorem mainEarlyCap (rows:List Nat)(n s t B:Nat)
 (hlen:rows.length=n) (hB:3≤B) (hn:bits n≤B) (hs:bits s≤B) (ht:bits t≤B)
 (hz:s=0 ∨ t=0) :
 ∃ p, Call program 7 [mainInput rows n s t] (.case ⟨"truth",2⟩ 0 (.tuple [])) p ∧ p≤mainBill B n := by
 have hb0:bits 0≤B:=by rw [show bits 0=1 by decide];omega
 have hb1:bits 1≤B:=by rw [show bits 1=1 by decide];omega
 have hb4:bits 4≤B:=by rw [show bits 4=3 by decide];omega
 have hb2:bits 2≤B:=by rw [show bits 2=2 by decide];omega
 have hb3:bits 3≤B:=by rw [show bits 3=2 by decide];omega
 have h4:=eq_cap hb4 hb4
 have hnn:=eq_cap hn hn
 have h0s:=eq_cap hb0 hs
 have h0t:=eq_cap hb0 ht
 have h00:=eq_cap hb0 hb0
 have h01:=compare_cap hb0 hb1
 have h11:=compare_cap hb1 hb1
 have hh : ∃ p, eval (mainOracle Z) [mainInput rows n s t] 256 mainBody = some (.case ⟨"truth",2⟩ 0 (.tuple []),p) ∧ p≤mainBill B n := by
   rcases hz with hz|hz
   · subst s
     simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h]
     simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet] at *
     omega
   · subst t
     by_cases hs0:s=0
     · subst s
       simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h]
       simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet] at *
       omega
     · have hsp:0<s:=Nat.pos_of_ne_zero hs0
       simp [eval,args,mainBody,mainInput,rowV,mainOracle,baseOracle,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,hlen,Value.h,hsp]
       simp [mainBill,scale668,Pair.le_def,Quote.price,Quote.known,localQuote,literalQuote,callQuote,qLen,qGet] at *
       omega
 obtain ⟨p,h,hp⟩:=hh
 exact ⟨p,⟨mainDef,mainBody,rfl,rfl,eval_sound (mainOracle_ok Z_ok) _ 256 _ _ _ h⟩,hp⟩
#print axioms mainEarlyCap
end LoomE4.Ramsey668
