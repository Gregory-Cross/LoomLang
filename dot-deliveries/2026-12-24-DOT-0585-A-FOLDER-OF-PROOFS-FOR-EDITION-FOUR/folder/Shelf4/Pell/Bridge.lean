import Shelf4.Content
import Shelf4.Compat.Acceptance
import Shelf4.Pell.Acceptance
namespace PellBoth576
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
open BothEditions
theorem lift_row (r:LoomE3.Pell501.Row) :
    lift (LoomE3.Pell576.pv r)=LoomE4.Pell576.pv r := by
  rcases r with ⟨m,z,a⟩
  simp [LoomE3.Pell576.pv,LoomE4.Pell576.pv,lift_tuple,lift_nat]
theorem lift_input (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    lift (LoomE3.Pell576.inputV d a0 x y rs)=LoomE4.Pell576.inputV d a0 x y rs := by
  simp [LoomE3.Pell576.inputV,LoomE4.Pell576.inputV,lift_tuple,lift_nat,List.map_map,lift_row,Function.comp_def]
theorem same_yes (v:LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.Pell576.program σ v k o ∧ o.result=.returned LoomE3.Pell576.yes) ↔
    (∃ σ k o, LoomE4.Runs LoomE4.Pell576.program σ (lift v) k o ∧ o.result=.returned LoomE4.Pell576.yes) := by
  rw [← LoomE3.value_iff_run,← LoomE4.value_iff_run,LoomE3.Pell576.positive_iff,LoomE4.Pell576.positive_iff]
  constructor
  · rintro ⟨d,a0,x,y,rs,rfl,h₁,h₂,h₃,h₄⟩
    exact ⟨d,a0,x,y,rs,lift_input _ _ _ _ _,h₁,h₂,h₃,h₄⟩
  · rintro ⟨d,a0,x,y,rs,h,h₁,h₂,h₃,h₄⟩
    rw [←lift_input] at h
    have hh:=congrArg lower h
    rw [lower_lift,lower_lift] at hh
    exact ⟨d,a0,x,y,rs,hh,h₁,h₂,h₃,h₄⟩
#print axioms same_yes
end PellBoth576
