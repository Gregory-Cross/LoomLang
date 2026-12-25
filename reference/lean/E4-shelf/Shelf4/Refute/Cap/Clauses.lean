import Shelf4.Refute.Cap.Rows
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def clauseZeroPrice : Pair:=⟨3,0⟩+(compareQuote 0 0).price
def clauseStepPrice (i p q:Nat)(r:Pair):Pair:=
 ⟨16,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+pickPrice i+
 lenPrice 2+(compareQuote 2 2).price+pickPrice 0+pickPrice 1+
 (orQuote p q).price+(compareQuote (p|||q) 0).price+r
theorem clauses_zero (T:List (List Nat)):
 Call program 0 [tableV T,.nat 0] yesV clauseZeroPrice:=by
 exact Or.inl ⟨def_clauses,body_clauses,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩
theorem clauses_step (T:List (List Nat))(i p q:Nat)(r:Pair)
 (h:T[i]?=some [p,q])
 (hc:Call program 0 [tableV T,.nat i] yesV r):
 Call program 0 [tableV T,.nat (i+1)] yesV (clauseStepPrice i p q r):=by
 let o:=extendO NoCalls 0 [tableV T,.nat i] yesV r
 have ho:=extendO_ok noCalls_ok hc
 have hsub:i+1-1=i:=by omega
 have hg:=table_get_hit T i [p,q] h
 have hl:=row_len [p,q]
 have h0:=row_get_hit [p,q] 0 p (by rfl)
 have h1:=row_get_hit [p,q] 1 q (by rfl)
 refine Or.inl ⟨def_clauses,body_clauses,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 by_cases hz:p|||q=0
 · simp [eval,args,body_clauses,primEvent,analyse,findArm,orderOf,order,hsub,hg,h0,h1,hl,option,yesV,o,extendO_hit,clauseStepPrice,pickPrice,lenPrice,pickQuote,Nat.add_comm 1 i,hz] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
 · simp [eval,args,body_clauses,primEvent,analyse,findArm,orderOf,order,hsub,hg,h0,h1,hl,option,yesV,o,extendO_hit,clauseStepPrice,pickPrice,lenPrice,pickQuote,Nat.add_comm 1 i,hz] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega

theorem clause_zero_cap (B:Nat)(hB:2≤B):clauseZeroPrice≤clauseBill B:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have hh:=cmp_cap h0 h0
 simp [clauseZeroPrice,clauseBill,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem clause_step_cap (B i p q:Nat)(r:Pair)(hB:2≤B)
 (hi:bits (i+1)≤B)(hp:bits p≤B)(hq:bits q≤B):
 clauseStepPrice i p q r≤clauseBill B+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤2) hB
 have hI:bits i≤B:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have c0:=cmp_cap hi h0
 have c1:=cmp_cap h2 h2
 have c2:=cmp_cap (or_width_cap hp hq) h0
 have sub:=sub_cap hi h1
 have orc:=or_cap hp hq
 have g0:=pick_cap hI
 have g1:=pick_cap h0
 have g2:=pick_cap h1
 have len:=len_cap h2
 simp [clauseStepPrice,clauseBill,qCmp,qSub,qBit,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem clauses_budget (T:List (List Nat))(i B:Nat)(hB:2≤B)(hi:bits i≤B)
 (hrows:∀ j,j<i→∃ p q,T[j]?=some [p,q] ∧ bits p≤B ∧ bits q≤B):
 ∃ r,Call program 0 [tableV T,.nat i] yesV r ∧ r≤scale (i+1) (clauseBill B):=by
 induction i with
 | zero=>exact ⟨clauseZeroPrice,clauses_zero T,by simpa [scale] using clause_zero_cap B hB⟩
 | succ i ih=>
   obtain ⟨p,q,h,pw,qw⟩:=hrows i (by omega)
   have hi0:bits i≤B:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
   obtain ⟨r,hr,hbr⟩:=ih hi0 (by intro j hj;exact hrows j (by omega))
   refine ⟨clauseStepPrice i p q r,clauses_step T i p q r h hr,?_⟩
   have hcap:=clause_step_cap B i p q r hB hi pw qw
   rw [scale_succ]
   simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
end LoomE4.RefuteCap
