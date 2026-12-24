import LoomE3.Programs.Loop
import LoomE3.Programs.Sum
import LoomE3.Programs.TupleSumWrong
/-
The sum of a tuple once more, by the lemma of `Loop.lean`. The proof by induction stays in `TupleSum.lean`.
-/
namespace LoomE3.TupleSumLoop
open TupleSum

/-- The sum of the first j fields. -/
def soFar (vs : List Value) (j : Nat) : Value := (vs.take j).foldl plus (.nat 0)
/-- What turn j finds: the tuple, the position, the sum so far. -/
def env (vs : List Value) (j : Nat) : List Value := [.tuple vs, .nat j, soFar vs j]
def cost (vs : List Value) (j : Nat) : Pair := testPrice vs.length j + nextPrice j (soFar vs j) (vs[j]?.getD .none)

theorem soFar_succ {vs : List Value} {j : Nat} (h : j < vs.length) : soFar vs (j + 1) = plus (soFar vs j) vs[j] := by
  rw [soFar, ← List.take_append_getElem h, List.foldl_append]; rfl

theorem turn (vs : List Value) (j : Nat) (h : j < vs.length) : Passes program (env vs j) body (env vs (j + 1)) body (cost vs j) := by
  rw [env, env, soFar_succ h, cost, List.getElem?_eq_getElem h]
  exact (passes_caseOf (computes_compare (computes_loc rfl) (computes_len (v := .tuple vs) (computes_loc rfl)))
    (by rw [orderOf_lt h]; rfl)).trans (passes_call (obtains_cons (computes_loc rfl) (obtains_two
      (computes_add (computes_loc rfl) computes_lit) (computes_prim (computes_loc rfl)
        (computes_get_inside (computes_loc rfl) (computes_loc rfl) (List.getElem?_eq_getElem h))))) rfl rfl)

theorem last (vs : List Value) :
    Computes program (env vs vs.length) body (vs.foldl plus (.nat 0)) (testPrice vs.length vs.length + read) := by
  rw [env, soFar, List.take_length]
  exact computes_caseOf (computes_compare (computes_loc rfl) (computes_len (v := .tuple vs) (computes_loc rfl)))
    (by rw [orderOf_eq]; rfl) (computes_loc rfl)

/-- What the loop does on any values, numbers or not: the counterpart of `TupleSum.go_computes`. -/
theorem go_computes (vs : List Value) : Computes program (env vs 0) body (vs.foldl plus (.nat 0))
    (upTo (cost vs) vs.length + (testPrice vs.length vs.length + read)) := loop (turn vs) (last vs)

theorem head (vs : List Value) : Passes program [.tuple vs] entry (env vs 0) body (read + (lit + lit) + callQuote.price) :=
  passes_call (obtains_cons (computes_loc rfl) (obtains_two computes_lit computes_lit)) rfl rfl

/-- The price as a sum over the turns. That it is the price of the first proof needs no calculation: there is only one. -/
theorem price_is_sum (vs : List Value) : fullPrice vs = entryQuote.price +
    (read + (lit + lit) + callQuote.price + (upTo (cost vs) vs.length + (testPrice vs.length vs.length + read))) :=
  ((any_tuple vs).unique (program_returns_whole rfl rfl ((head vs).computes (go_computes vs)))).2

/-- Where the whole run ends if the allowance pays the way in and the first j rounds, and not the round after them: in that round.
Nothing is said of an allowance that ends before the first round, or in the last stay after all rounds. -/
theorem refused_in_round (vs : List Value) {j : Nat} (hj : j < vs.length) {k : Pair} {o : Outcome}
    (h : entryQuote.price + (read + (lit + lit) + callQuote.price) + upTo (cost vs) j ≤ k)
    (h' : ¬ entryQuote.price + (read + (lit + lit) + callQuote.price) + upTo (cost vs) (j + 1) ≤ k)
    (ho : Runs program none (.tuple vs) k o) :
    ∃ t' b r q, k = entryQuote.price + (read + (lit + lit) + callQuote.price) + upTo (cost vs) j + b ∧
      Reach program none (start (.tuple vs) k) ⟨.eval (env vs j) body, [], b, t'⟩ ∧ o.result = .cut r ∧
      total o.trace = entryQuote.price + (read + (lit + lit) + callQuote.price) + upTo (cost vs) j + q ∧
      q ≤ cost vs j ∧ ¬ cost vs j ≤ q := program_loop_cut rfl rfl (head vs) (turn vs) hj h h' ho

/-! ## What the lemma refuses -/

/-- A round has no other price than `cost`. -/
theorem round_price (vs : List Value) (j : Nat) (h : j < vs.length) {p : Pair}
    (hp : Passes program (env vs j) body (env vs (j + 1)) body p) : p = cost vs j :=
  hp.one_price (turn vs j h) (loop (env := fun i => env vs (j + 1 + i)) (cost := fun i => cost vs (j + 1 + i))
    (n := vs.length - (j + 1)) (fun i hi => turn vs _ (by omega))
    (by rw [show j + 1 + (vs.length - (j + 1)) = vs.length by omega]; exact last vs))

/-- So a round for which the unit of work of its call is forgotten is no round. -/
theorem call_forgotten (vs : List Value) (j : Nat) (h : j < vs.length) {p : Pair} (hp : p + callQuote.price = cost vs j) :
    ¬ Passes program (env vs j) body (env vs (j + 1)) body p := fun hx => by
  have := congrArg Pair.W hp
  rw [round_price vs j h hx] at this
  exact absurd this (by show (cost vs j).W + 1 ≠ _; omega)

/-- The body of the version that never raises its index (`TupleSumWrong.noStep`). -/
def stuck : Expr :=
  .caseOf (at_ "test") (.prim (at_ "cmp") .compare (.loc (at_ "i1") 1) (.len (at_ "len") (.loc (at_ "t1") 0))) order
    [(0, .call (at_ "rec") 1 [.loc (at_ "t3") 1,
      .prim (at_ "up") .add (.loc (at_ "i2") 2) (.lit (at_ "one") (.nat 0)),
      .prim (at_ "add") .add (.loc (at_ "s1") 3) (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2))])]
    (some (.loc (at_ "s2") 2))

def stuckCost (v : Value) (vs : List Value) (s : Value) : Pair :=
  testPrice (v :: vs).length 0 + (read + ((read + lit + (addQuote 0 0).price) + (read + (read + read +
    Quote.price (.known .getInside (2 + bits 0) 0)) + (primEvent .add s v).1.price)) + callQuote.price)

theorem stuck_turn (v : Value) (vs : List Value) (s : Value) :
    Passes TupleSumWrong.noStep [.tuple (v :: vs), .nat 0, s] stuck [.tuple (v :: vs), .nat 0, plus s v] stuck (stuckCost v vs s) :=
  (passes_caseOf (computes_compare (computes_loc rfl) (computes_len (v := .tuple (v :: vs)) (computes_loc rfl)))
    (by rw [orderOf_lt (show 0 < (v :: vs).length from Nat.succ_pos _)]; rfl)).trans
    (passes_call (d := ⟨"go", 3, .plain stuck⟩) (obtains_cons (computes_loc rfl) (obtains_two
      (computes_add (x := 0) (y := 0) (computes_loc rfl) computes_lit) (computes_prim (computes_loc rfl)
        (computes_get_inside (vs := v :: vs) (n := 0) (computes_loc rfl) (computes_loc rfl) rfl)))) rfl rfl)

/-- On every tuple with a field this version is refused with every allowance: it reads the first field again and again. -/
theorem noStep_endless (v : Value) (vs : List Value) {k : Pair} {o : Outcome}
    (ho : Runs TupleSumWrong.noStep none (.tuple (v :: vs)) k o) : ∃ r, o.result = .cut r := by
  refine program_endless (e₀ := entry) (e := stuck)
    (env := fun j => [.tuple (v :: vs), .nat 0, (List.replicate j v).foldl plus (.nat 0)])
    (cost := fun j => stuckCost v vs ((List.replicate j v).foldl plus (.nat 0)))
    rfl rfl (passes_call (obtains_cons (computes_loc rfl) (obtains_two computes_lit computes_lit)) rfl rfl)
    (fun j => ?_) (fun j => ?_) ho
  · rw [show (List.replicate (j + 1) v).foldl plus (.nat 0) = plus ((List.replicate j v).foldl plus (.nat 0)) v by
      rw [List.replicate_succ', List.foldl_append]; rfl]
    exact stuck_turn v vs _
  · show 1 ≤ _ + (_ + 1); omega

/-- The recursion of `Programs/Sum.lean` is no loop in this sense: the call stands in `add(n, sum(n − 1))`, so the answer for
n is still to be made from the answer for n − 1. No price makes a turn of it. -/
theorem sum_is_no_loop (n : Nat) (p : Pair) : ¬ Passes Sum.program [.nat (n + 1)] Sum.body [.nat n] Sum.body p := fun h => by
  have := ((h.computes (Sum.computes n)).unique (Sum.computes (n + 1))).1
  simp only [Sum.sumTo, Value.nat.injEq] at this
  omega

end LoomE3.TupleSumLoop
