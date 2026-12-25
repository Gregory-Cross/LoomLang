import LoopKit703
namespace LoomE3.Countdown703
open LoopKit703
def s (x : String) : Site := ⟨"down",x⟩
-- Source: test n=0; otherwise call down(n-1).
def body : Expr := .caseOf (s "case")
  (.prim (s "cmp") .compare (.loc (s "n") 0) (.lit (s "zero") (.nat 0))) order
  [(1,.lit (s "result") (.nat 0))] (some (.call (s "rec") 0
    [.prim (s "sub") .sub (.loc (s "next") 0) (.lit (s "one") (.nat 1))]))
def program : Program := ⟨[],[⟨"down",1,.plain body⟩],0⟩
-- The quote recurrence counts the actual selected path.
def test (n : Nat) := localQuote.price + literalQuote.price + (compareQuote n 0).price
def cap : Nat → Pair
  | 0 => test 0 + literalQuote.price
  | n+1 => test (n+1) + (localQuote.price+literalQuote.price+(subQuote (n+1) 1).price+callQuote.price+cap n)
-- Invariant: input is natural; result is zero.
theorem body_cap (n : Nat) : Bound program [.nat n] body (.nat 0) (cap n) := by
  -- Choose the countdown index, with no additional state.
  refine countdown (fun _ (_:Unit)=>True) (fun i _=>Bound program [.nat i] body (.nat 0) (cap i)) ?_ ?_ n () trivial
  · intro _ _
    -- Zero: compare selects the literal return.
    exact case_bound (exact_bound (computes_compare (computes_loc rfl) computes_lit))
      rfl (exact_bound computes_lit)
  · intro i _ _
    refine ⟨(),trivial,?_⟩
    intro ih
    -- Positive: selected branch obtains n-1 and calls the smaller state once.
    exact case_bound (exact_bound (computes_compare (computes_loc rfl) computes_lit))
      rfl (call_bound (exact_args (obtains_one (computes_sub (computes_loc rfl) computes_lit))) rfl rfl ih)
-- Add entry once, and obtain the actual returned logical run with covered price.
theorem enough (n : Nat) : ∃ p, Returns program (.nat n) (.nat 0) p ∧ p≤entryQuote.price+cap n :=
  whole rfl rfl (body_cap n)
#print axioms enough
end LoomE3.Countdown703
