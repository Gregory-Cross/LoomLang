import FlowMath
namespace Flow16
def exampleNet : List Edge :=
  [⟨0,1,5,5⟩,⟨0,1,2,2⟩,⟨1,2,6,6⟩,⟨1,0,1,1⟩,⟨2,1,1,0⟩,⟨1,1,7,4⟩]
/-- Parallel arcs, positive incoming source, outgoing sink arc, positive self-loop. -/
theorem example_feasible : Feasible 3 0 2 6 exampleNet := by
  constructor
  · intro e he
    simp [exampleNet] at he
    rcases he with rfl|rfl|rfl|rfl|rfl|rfl <;> decide
  · intro i hi
    have h : i=0 ∨ i=1 ∨ i=2 := by omega
    rcases h with rfl|rfl|rfl <;> decide
example : cutCap exampleNet 3=6 := by decide
example : outFlow exampleNet 0=7 := by decide
example : inFlow exampleNet 0=1 := by decide
example : Optimal 3 0 2 6 exampleNet :=
  certificate_optimal 3 0 2 6 exampleNet 3 example_feasible (by decide) (by decide) (by decide) (by decide) (by decide)
example : ¬ Feasible 3 0 2 7 exampleNet := by
  intro h
  have he := h.2 0 (by decide)
  simp [exampleNet,outFlow,inFlow,sumBy] at he
end Flow16
