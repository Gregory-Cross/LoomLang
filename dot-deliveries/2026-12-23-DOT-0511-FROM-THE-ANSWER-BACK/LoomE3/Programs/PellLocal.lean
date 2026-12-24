import LocalEval
import InverseEntry
open LoomE3 Shelf10 Proof506 Entry506 Turn506 Finish506 JoinRows506 InverseEntry506
open LoomE3.LocalEval
namespace PellLocal511
set_option maxRecDepth 100000
set_option maxHeartbeats 16000000

/-- Only named successful helpers and terminal calls are certified here. -/
def oracle : Oracle
  | 0, [.nat _] => some (.value (.nat 1))
  | 2, [.nat x,.nat y] => some (.value (.nat (x*y)))
  | 8, [.case c j (.tuple [])] =>
    if c=order ∧ j<3 then some (.value (.nat (if j=1 then 1 else 0))) else none
  | 4, args => some (.transfer args (root finishDef))
  | 5, args => some (.transfer args (root loopDef))
  | _,_ => none

/-- Oracle calls are discharged by original, priced computation lemmas. -/
theorem oracle_sound : OracleSound shelf oracle := by
  intro env s f es vs p a hs ha
  unfold oracle at ha
  split at ha
  · rename_i x
    simp at ha; subst a
    obtain ⟨q,hq⟩ := isnatNat x
    exact ⟨_,computes_call hs rfl rfl hq⟩
  · rename_i x y
    simp at ha; subst a
    obtain ⟨q,hq⟩ := multiply x y
    exact ⟨_,computes_call hs rfl rfl hq⟩
  · rename_i c j
    split at ha
    · rename_i h
      obtain ⟨rfl,hj⟩ := h
      have hj' : j=0 ∨ j=1 ∨ j=2 := by omega
      rcases hj' with rfl | rfl | rfl <;> simp at ha <;> subst a
      all_goals exact ⟨_,computes_call_ruled hs rfl rfl rfl computes_lit⟩
    · contradiction
  · simp at ha; subst a; exact ⟨_,passes_call hs rfl rfl⟩
  · simp at ha; subst a; exact ⟨_,passes_call hs rfl rfl⟩
  · contradiction

#print axioms oracle_sound
end PellLocal511
