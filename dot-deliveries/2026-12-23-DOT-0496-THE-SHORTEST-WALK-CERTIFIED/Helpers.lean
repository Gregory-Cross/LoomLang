import ShortestShelf
namespace LoomE3.ShortestShelf
theorem lt_computes (P : Program) (x y : Nat) :
  Computes P [.nat x, .nat y] ltBody (Edges.bool (decide (x < y))) (Edges.cmpPrice x y) := by
  have h : Computes P [.nat x, .nat y] _ _ _ := computes_compare (s := ⟨"lt", "s001"⟩) (x := x) (y := y)
    (l := .loc ⟨"lt", "s002"⟩ 0) (r := .loc ⟨"lt", "s003"⟩ 1)
    (computes_loc rfl) (computes_loc rfl)
  rcases Nat.lt_trichotomy x y with hx | rfl | hx
  · rw [orderOf_lt hx] at h
    rw [show decide (x < y) = true by simp; omega]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_eq] at h
    rw [show decide (x < x) = false by simp]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_gt hx] at h
    rw [show decide (x < y) = false by simp; omega]; exact computes_caseOf h rfl computes_lit

theorem edges_has : Edges.Has program Edges.shelf := by
  intro q hq
  simp only [Edges.defs, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

def signedPair (a b : Nat) : Value := .tuple [.nat a, .nat b]
def ineqPrice (aa ab ba bb wa wb : Nat) : Pair :=
  let get0 := Edges.read + Edges.lit + Edges.getAt 0
  let get1 := Edges.read + Edges.lit + Edges.getAt 1
  let lhs := (get0 + get1 + (addQuote ba ab).price) + get1 + (addQuote (ba+ab) wb).price
  let rhs := (get0 + get0 + (addQuote aa wa).price) + get1 + (addQuote (aa+wa) bb).price
  lhs + rhs + Edges.call + Edges.cmpPrice (ba+ab+wb) (aa+wa+bb)
theorem ineq_computes (aa ab ba bb wa wb : Nat) :
  Computes program [signedPair aa ab, signedPair ba bb, signedPair wa wb] ineqBody
    (Edges.bool (decide (ba+ab+wb ≤ aa+wa+bb))) (ineqPrice aa ab ba bb wa wb) := by
  unfold ineqBody ineqPrice
  exact computes_call (obtains_two
    (computes_add (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_get_inside (computes_loc rfl) computes_lit rfl))
      (computes_get_inside (computes_loc rfl) computes_lit rfl))
    (computes_add (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_get_inside (computes_loc rfl) computes_lit rfl))
      (computes_get_inside (computes_loc rfl) computes_lit rfl)))
    edges_has.le rfl (Edges.le_computes _ _)

#print axioms lt_computes
#print axioms edges_has
#print axioms ineq_computes
end LoomE3.ShortestShelf
