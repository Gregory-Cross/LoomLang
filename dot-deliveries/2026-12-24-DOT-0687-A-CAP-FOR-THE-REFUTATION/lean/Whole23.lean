import Clauses23
import Steps23
import Consequence23
namespace LoomE4.Refute
open ExactBody687
set_option maxRecDepth 20000
set_option maxHeartbeats 30000000

/-- Every row is natural-valued and has at least two masks. Initial clauses
are exactly two fields. Actual lengths and every offered hint contribute to B.
No premise says the purported proof is mathematically valid. -/
theorem whole_budget (T:List (List Nat))(m B:Nat)(hB:2≤B)(hm:m≤T.length)
 (hN:bits T.length≤B)
 (hClauses:∀ j,j<m→∃ p q,T[j]?=some [p,q] ∧ bits p≤B ∧ bits q≤B)
 (hrows:rowsOK T B)(hwidth:∀ row∈T,∀ x∈row,bits x≤B)
 (hClen:∀ row∈T,bits row.length≤B):
 ∃ v p,Returns program (inputV T m) v p ∧ p≤wholeCap B m (T.length-m) (tailHints T m):=by
 have hmB:bits m≤B:=Nat.le_trans (bits_mono hm) hN
 have hc:followCallback T B:=by
   intro k a b hs hrow hk
   let c:=a::b::hs
   have hmem:c∈T:=List.mem_of_getElem? hrow
   have hl:=hClen c hmem
   have hcw:=hwidth c hmem
   have hka:bits k≤B:=Nat.le_trans (bits_mono (by omega:k≤T.length)) hN
   have ha:bits a≤B:=hcw a (by simp [c])
   have hb:bits b≤B:=hcw b (by simp [c])
   exact follows_budget T c k 2 hs.length a b B hB (by omega) hka (by simp [c];omega) hl ha hb hcw hrows
 obtain ⟨p,hp,hbp⟩:=clauses_budget T m B hB hmB hClauses
 obtain ⟨v,r,hr,hbr⟩:=steps_budget_join T B m (T.length-m) hB (by omega) hN hrows hc
 have hcall:=main_yes T m v p (beginPrice r) hp (begin_yes T m v r hr)
 have hcap:=main_cap B p r hB
 refine ⟨v,entryQuote.price+mainPrice p (beginPrice r),hcall,?_⟩
 simp [wholeCap,tailCap,stepUnit,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem every_typed_price (T:List (List Nat))(m B:Nat)(hB:2≤B)(hm:m≤T.length)
 (hN:bits T.length≤B)
 (hClauses:∀ j,j<m→∃ p q,T[j]?=some [p,q] ∧ bits p≤B ∧ bits q≤B)
 (hrows:rowsOK T B)(hwidth:∀ row∈T,∀ x∈row,bits x≤B)
 (hClen:∀ row∈T,bits row.length≤B)
 (k:Pair)(o:Outcome)(ho:Runs program none (inputV T m) k o):
 total o.trace≤wholeCap B m (T.length-m) (tailHints T m):=by
 obtain ⟨v,p,hr,hp⟩:=whole_budget T m B hB hm hN hClauses hrows hwidth hClen
 exact every_price_of_Returns hr hp k o ho

theorem every_typed_enough (T:List (List Nat))(m B:Nat)(hB:2≤B)(hm:m≤T.length)
 (hN:bits T.length≤B)
 (hClauses:∀ j,j<m→∃ p q,T[j]?=some [p,q] ∧ bits p≤B ∧ bits q≤B)
 (hrows:rowsOK T B)(hwidth:∀ row∈T,∀ x∈row,bits x≤B)
 (hClen:∀ row∈T,bits row.length≤B):
 ∃ v o,Runs program none (inputV T m) (wholeCap B m (T.length-m) (tailHints T m)) o ∧ o.result=.returned v:=by
 obtain ⟨v,p,hr,hp⟩:=whole_budget T m B hB hm hN hClauses hrows hwidth hClen
 obtain ⟨o,ho,hv,_⟩:=enough_of_Returns hr hp
 exact ⟨v,o,ho,hv⟩
#print axioms every_price_of_Returns
#print axioms whole_budget
#print axioms every_typed_price
#print axioms every_typed_enough
end LoomE4.Refute
