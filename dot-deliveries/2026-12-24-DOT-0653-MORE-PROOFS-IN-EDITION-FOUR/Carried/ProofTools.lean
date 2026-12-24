import LoomE4.Programs.Loop
namespace LoomE4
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

end ProofTools
end LoomE4
