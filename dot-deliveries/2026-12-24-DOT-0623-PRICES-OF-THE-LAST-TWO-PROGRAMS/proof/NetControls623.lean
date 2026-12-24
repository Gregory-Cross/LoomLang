import NetPrice623
namespace LoomE4.Network
open Price623
-- Independent small fixed-width intrinsic calculation. No altered proof/source.
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
theorem tiny_trial: trial program (question 0 []) 11 = some (.returned yes,⟨602,43⟩) := by rfl
theorem tiny_price:rawPrice (question 0 [])=⟨602,43⟩ := by
 unfold rawPrice rawExact Price623.exact
 have hh:=(seek (trial program (question 0 [])) ⟨0,by obtain ⟨v,p,hp⟩:=raw_has_price (question 0 []);exact trialExists program (question 0 []) v p hp⟩).property
 exact congrArg Prod.snd (trialSame hh tiny_trial)
theorem omit_entry_insufficient:¬rawPrice (question 0 [])≤⟨601,43⟩ := by rw [tiny_price];intro h;exact (by decide : ¬602≤601) h.1
theorem omit_construction_insufficient:¬rawPrice (question 0 [])≤⟨602,0⟩ := by rw [tiny_price];intro h;exact (by decide : ¬43≤0) h.2
#print axioms tiny_trial
#print axioms tiny_price
#print axioms omit_entry_insufficient
#print axioms omit_construction_insufficient
end LoomE4.Network
