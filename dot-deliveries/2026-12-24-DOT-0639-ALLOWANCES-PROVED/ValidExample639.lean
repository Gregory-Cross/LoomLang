import ColourAllowance639
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
theorem empty_evidence:Evidence 0 0 [] [] [] := by simp [Evidence]
theorem empty_allowance: ∃ o,Runs program none (enc 0 0 [] [] []) (nKGrant 0 0) o ∧ o.result=.returned (.nat 1) ∧ total o.trace≤nKGrant 0 0 :=
 valid_allowance 0 0 [] [] [] empty_evidence
theorem triangle_evidence:Evidence 3 3 [6,5,3] [0,1,2] [0,1,2] := by
 refine ⟨rfl,rfl,rfl,by decide,?_,?_,?_,?_,?_,?_,?_⟩
 · intro r hr
   simp at hr
   rcases hr with rfl|rfl|rfl <;> decide
 · intro i hi
   have h:i=0∨i=1∨i=2:=by omega
   rcases h with rfl|rfl|rfl <;> decide
 · intro i j hi hj
   have h:i=0∨i=1∨i=2:=by omega
   have h':j=0∨j=1∨j=2:=by omega
   rcases h with rfl|rfl|rfl <;> rcases h' with rfl|rfl|rfl <;> decide
 · intro c hc
   simp at hc
   rcases hc with rfl|rfl|rfl <;> decide
 · intro i j hi hj
   have h:i=0∨i=1∨i=2:=by omega
   have h':j=0∨j=1∨j=2:=by omega
   rcases h with rfl|rfl|rfl <;> rcases h' with rfl|rfl|rfl <;> decide
 · intro q hq
   simp at hq
   rcases hq with rfl|rfl|rfl <;> decide
 · decide

theorem triangle_allowance:∃ o,Runs program none (enc 3 3 [6,5,3] [0,1,2] [0,1,2]) (nKGrant 3 3) o ∧ o.result=.returned (.nat 1) ∧ total o.trace≤nKGrant 3 3 :=
 valid_allowance 3 3 _ _ _ triangle_evidence
#print axioms empty_allowance
#print axioms triangle_allowance
end LoomE4.ColourBound639
