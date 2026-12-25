import Shelf4.Content
import Shelf.Pell.Any
import Shelf4.Pell.Contract
/-
Program 10 gives the yes to the same inputs in both editions.
-/
namespace PellBoth
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
open BothEditions LoomE4.ShelfPell
theorem lift_row (r:LoomE3.Pell501.Row) :
    lift (LoomE3.Shelf10.pv r)=LoomE4.ShelfPell.pv r := by
  rcases r with ⟨m,z,a⟩
  simp [LoomE3.Shelf10.pv,LoomE4.ShelfPell.pv,lift_tuple,lift_nat]
theorem lift_input (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    lift (LoomE3.Shelf10.inputV d a0 x y rs)=LoomE4.ShelfPell.inputV d a0 x y rs := by
  simp [LoomE3.Shelf10.inputV,LoomE3.Shelf10.periodV,LoomE4.ShelfPell.inputV,lift_tuple,lift_nat,List.map_map,lift_row,Function.comp_def]
theorem same_yes (v:LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.Shelf10.shelf σ v k o ∧ o.result=.returned LoomE3.ShelfPell.least) ↔
    (∃ σ k o, LoomE4.Runs LoomE4.ShelfPell.program σ (lift v) k o ∧ o.result=.returned LoomE4.ShelfPell.yes) := by
  rw [← LoomE3.value_iff_run,← LoomE4.value_iff_run,show LoomE3.Shelf10.shelf.entry=6 from rfl,LoomE3.ShelfPell.yes_iff,LoomE4.ShelfPell.positive_iff]
  constructor
  · rintro ⟨d,a0,x,y,rs,rfl,h₂,h₃,h₄⟩
    exact ⟨d,a0,x,y,rs,lift_input _ _ _ _ _,strict_root_pos h₂,h₂,h₃,h₄⟩
  · rintro ⟨d,a0,x,y,rs,h,_,h₂,h₃,h₄⟩
    rw [←lift_input] at h
    have hh:=congrArg lower h
    rw [lower_lift,lower_lift] at hh
    exact ⟨d,a0,x,y,rs,hh,h₂,h₃,h₄⟩
end PellBoth
