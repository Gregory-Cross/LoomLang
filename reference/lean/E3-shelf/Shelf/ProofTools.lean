import LoomE3.Programs.Loop
namespace LoomE3
namespace ProofTools
/-- A single successful comparison branch and its common else. Choice of branch is positional. -/
theorem compareEQ {P env s c l r yes no x y p q u v w z}
    (hl : Computes P env l (.nat x) p) (hr : Computes P env r (.nat y) q)
    (hy : x = y → Computes P (Value.empty :: env) yes v u)
    (hn : ¬ x = y → Computes P env no z w) :
    Computes P env (.caseOf s (.prim c .compare l r) order [(1,yes)] (some no))
      (if x = y then v else z) (p + q + (compareQuote x y).price + if x = y then u else w) := by
  have h := computes_compare (s := c) hl hr
  by_cases hx : x = y
  · rw [ite_eq_left hx, ite_eq_left hx]; subst y; rw [orderOf_eq] at h
    exact computes_caseOf h rfl (hy rfl)
  · rw [ite_eq_right hx, ite_eq_right hx]
    by_cases he : x < y
    · rw [orderOf_lt he] at h
      exact computes_caseOf h rfl (hn hx)
    · rw [orderOf_gt (show y < x by omega)] at h
      exact computes_caseOf h rfl (hn hx)

theorem _root_.LoomE3.Behaves.cast {P : Program} {σ : Schedule} {x : Value} {e : End} {p q : Pair} (h : Behaves P σ x e p) (hp : p = q) :
    Behaves P σ x e q := hp ▸ h

/-- From the behaviour without a schedule to any run, with any allowance and under any schedule: it ends in e and paid p, or the
allowance doesn't cover p and the run is refused for a kind that was too small, or it was interrupted. -/
theorem _root_.LoomE3.Behaves.any_run {P : Program} {σ : Schedule} {x : Value} {e : End} {p k : Pair} {o : Outcome}
    (h : Behaves P none x e p) (ho : Runs P σ x k o) :
    (p ≤ k ∧ o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∨
    (¬ p ≤ k ∧ ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) ∨
    ∃ i out, o.result = .interrupted i out := by
  rcases runs_without_schedule ho with hi | ho
  · exact .inr (.inr hi)
  obtain ⟨o', _, hu, h₁, h₂⟩ := h k
  obtain rfl := hu o ho
  by_cases hk : p ≤ k
  · exact .inl ⟨hk, h₁ hk⟩
  · exact .inr (.inl ⟨hk, h₂ hk⟩)

end ProofTools
end LoomE3
