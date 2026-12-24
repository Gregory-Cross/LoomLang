import NetComplete
open LoomE4
/-- Change P4 is empty: with allowance 0 no run of the program returns anything. -/
theorem zero (σ : Schedule) (v o : Value) (out : Outcome) (h : Runs Net600.program σ v ⟨0,0⟩ out) : out.result ≠ .returned o := by
  have hw : (0:Nat) < entryQuote.work := by decide
  have hs : ∃ o', step Net600.program σ (start v ⟨0,0⟩) = .stop o' ∧ ∀ x, o'.result ≠ .returned x := by
    simp only [step, start, plan, pay, hw, if_pos]
    split
    · cases σ <;> exact ⟨_, rfl, by simp⟩
    · exact ⟨_, rfl, by simp⟩
  obtain ⟨o', hs, hn⟩ := hs
  have := runs_iff.1 h
  rw [outcome, run_stop hs] at this
  exact this ▸ hn o
#print axioms zero
