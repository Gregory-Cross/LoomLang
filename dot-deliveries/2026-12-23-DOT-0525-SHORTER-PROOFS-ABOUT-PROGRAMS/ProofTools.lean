import LoomE3.Programs.Loop
namespace LoomE3
namespace ProofTools
/-- An exact price and selected branch for a ruled function. -/
def RuleResult (P : Program) (rs : List Rule) (args : List Value) (v : Value) (p : Pair) : Prop :=
  ∃ env e, firstMatch rs args = some (env,e) ∧ Computes P env e v p

theorem ruled {P env s f es vs d rs v p q}
    (hs : Obtains P env es vs p) (hd : P.defs[f]? = some d)
    (hb : d.body = .ruled rs) (hr : RuleResult P rs vs v q) :
    Computes P env (.call s f es) v (p + callQuote.price + q) := by
  obtain ⟨_,_,hm,hc⟩ := hr
  exact computes_call_ruled hs hd hb hm hc

/-- A pair field on a local followed by further reasoning. -/
def readField (s a i : Site) (j k : Nat) : Expr :=
  .get s (.loc a j) (.lit i (.nat k))
def fieldPrice (k : Nat) : Pair :=
  localQuote.price + literalQuote.price + Quote.price (.known .getInside (2 + bits k) 0)
theorem field {P env s a i j k vs v}
    (h : env[j]? = some (.tuple vs)) (hv : vs[k]? = some v) :
    Computes P env (readField s a i j k) v (fieldPrice k) :=
  computes_get_inside (computes_loc h) computes_lit hv

/-- A single successful comparison branch and its common else. Choice of branch is positional. -/
theorem compareLT {P env s c l r yes no x y p q u v w z}
    (hl : Computes P env l (.nat x) p) (hr : Computes P env r (.nat y) q)
    (hy : x < y → Computes P (Value.empty :: env) yes v u)
    (hn : ¬ x < y → Computes P env no z w) :
    Computes P env (.caseOf s (.prim c .compare l r) order [(0,yes)] (some no))
      (if x < y then v else z) (p + q + (compareQuote x y).price + if x < y then u else w) := by
  have h := computes_compare (s := c) hl hr
  by_cases hx : x < y
  · rw [ite_eq_left hx, ite_eq_left hx]; rw [orderOf_lt hx] at h
    exact computes_caseOf h rfl (hy hx)
  · rw [ite_eq_right hx, ite_eq_right hx]
    by_cases he : x = y
    · subst y
      rw [orderOf_eq] at h
      exact computes_caseOf h rfl (hn hx)
    · rw [orderOf_gt (show y < x by omega)] at h
      exact computes_caseOf h rfl (hn hx)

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

/-- Guards paid in order, last stay returns the claimed value. -/
theorem guards {P e v q} {env : Nat → List Value} {cost : Nat → Pair} {n}
    (steps : ∀ j, j < n → Passes P (env j) e (env (j+1)) e (cost j))
    (last : Computes P (env n) e v q) :
    Computes P (env 0) e v (upTo cost n + q) := loop steps last

/-- A verified helper may be used at any remaining balance and stack: the exact charge is retained. -/
theorem helper {P env s f es vs d e v p q}
    (args : Obtains P env es vs p) (hd : P.defs[f]? = some d)
    (hb : d.body = .plain e) (h : Computes P vs e v q) :
    Computes P env (.call s f es) v (p + callQuote.price + q) :=
  computes_call args hd hb h
end ProofTools
end LoomE3
