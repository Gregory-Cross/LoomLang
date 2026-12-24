import Shelf.Pell.Acceptance576
import Shelf4.Pell.Acceptance
namespace PellBoth576
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
def lift : LoomE3.Value → LoomE4.Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.attach.map fun v=>lift v.val)
  | .case c j v => .case ⟨c.name,c.count⟩ j (lift v)
termination_by v => sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have hh:=List.sizeOf_lt_of_mem v.property; omega
def lower : LoomE4.Value → LoomE3.Value
  | .nat n => .nat n
  | .tuple vs => .tuple (vs.attach.map fun v=>lower v.val)
  | .case c j v => .case ⟨c.name,c.count⟩ j (lower v)
termination_by v => sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have hh:=List.sizeOf_lt_of_mem v.property; omega
theorem lift_tuple (vs:List LoomE3.Value) : lift (.tuple vs) = .tuple (vs.map lift) := by
  rw [lift,List.attach_map_val]
theorem lower_tuple (vs:List LoomE4.Value) : lower (.tuple vs) = .tuple (vs.map lower) := by
  rw [lower,List.attach_map_val]
theorem lift_nat (n:Nat) : lift (.nat n)=.nat n := by rw [lift]
theorem lower_nat (n:Nat) : lower (.nat n)=.nat n := by rw [lower]
theorem lift_case (c:LoomE3.Choice) (j:Nat) (v:LoomE3.Value) : lift (.case c j v)=.case ⟨c.name,c.count⟩ j (lift v) := by rw [lift]
theorem lower_case (c:LoomE4.Choice) (j:Nat) (v:LoomE4.Value) : lower (.case c j v)=.case ⟨c.name,c.count⟩ j (lower v) := by rw [lower]
theorem lower_lift (v:LoomE3.Value) : lower (lift v)=v := by
  cases v with
  | nat n => simp [lift_nat,lower_nat]
  | case c j v =>
    rw [lift_case,lower_case,lower_lift v]
  | tuple vs =>
    rw [lift_tuple,lower_tuple,List.map_map]
    congr 1
    calc
      _ = vs.map id := List.map_congr_left (fun x hx => lower_lift x)
      _ = vs := List.map_id _
termination_by sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have := List.sizeOf_lt_of_mem hx; omega
theorem lift_lower (v:LoomE4.Value) : lift (lower v)=v := by
  cases v with
  | nat n => simp [lift_nat,lower_nat]
  | case c j v =>
    rw [lower_case,lift_case,lift_lower v]
  | tuple vs =>
    rw [lower_tuple,lift_tuple,List.map_map]
    congr 1
    calc
      _ = vs.map id := List.map_congr_left (fun x hx => lift_lower x)
      _ = vs := List.map_id _
termination_by sizeOf v
decreasing_by
  all_goals simp_wf
  all_goals first | omega | have := List.sizeOf_lt_of_mem hx; omega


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
