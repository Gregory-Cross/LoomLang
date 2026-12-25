import Shelf4.Count.Program
import Shelf4.Count.Sieve
namespace LoomE4.ShelfCount
open CountGenerated Count
/-! The program computes what Sieve.lean speaks of. Hence every run on a number n that returns something returns how many primes are below n. -/

abbrev program := CountGenerated.program

/-- `case order compare(l, r) of 0 -> y else -> z` on two numbers. -/
theorem ev_less {call : Nat → List Value → Option Value} {env : List Value} {s s' : Site} {l r y z : Expr} {a b : Nat}
    (hl : ev call env l = some (.nat a)) (hr : ev call env r = some (.nat b)) :
    ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(0, y)] (some z)) =
      if a < b then ev call (.empty :: env) y else ev call env z := by
  by_cases h : a < b
  · simp [ev, hl, hr, primEvent, orderOf, order, evArms, evElse, h, Value.empty]
  · by_cases e : a = b <;> simp [ev, hl, hr, primEvent, orderOf, order, evArms, evElse, h, e]

/-- The same with the arm for equal. -/
theorem ev_equal {call : Nat → List Value → Option Value} {env : List Value} {s s' : Site} {l r y z : Expr} {a b : Nat}
    (hl : ev call env l = some (.nat a)) (hr : ev call env r = some (.nat b)) :
    ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(1, y)] (some z)) =
      if a = b then ev call (.empty :: env) y else ev call env z := by
  by_cases h : a < b
  · simp [ev, hl, hr, primEvent, orderOf, order, evArms, evElse, h, Nat.ne_of_lt h, Value.empty]
  · by_cases e : a = b <;> simp [ev, hl, hr, primEvent, orderOf, order, evArms, evElse, h, e, Value.empty]

macro "steps" : tactic => `(tactic| simp only [ev_loc, ev_lit, ev_let, ev_call, ev_prim, evs, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ,
  add_nat, sub_nat, mul_nat, and_nat, or_nat, xor_nat, shl_nat, shr_nat])

theorem repeat_value (v s n : Nat) (hs : 0 < s) : program.value 3 [.nat v, .nat s, .nat n] = some (.nat (repeatMask v s n)) := by
  rw [value_repeat, body_repeat, ev_less (a := s) (b := n) (by steps) (by steps), repeatMask]
  split
  · next h => steps; rw [repeat_value _ (s + s) n (by omega), ite_eq_left ⟨hs, h⟩]
  · next h => steps; rw [ite_eq_right (by omega)]
termination_by n - s

theorem strike_value (p sq n a : Nat) (hp : 0 < p) : program.value 2 [.nat p, .nat sq, .nat n, .nat a] = some (.nat (strike p sq n a)) := by
  rw [value_strike, body_strike]
  steps
  rw [repeat_value 1 p (n - sq) hp]
  steps
  rfl

theorem sieve_value (p n a : Nat) (hp : 0 < p) : program.value 1 [.nat p, .nat n, .nat a] = some (.nat (sieve n p a)) := by
  rw [value_sieve, body_sieve, ev_let, ev_prim]
  steps
  rw [ev_less (a := p * p) (b := n) (by steps) (by steps), sieve]
  split
  · next h =>
    have := Nat.mul_le_mul_left p (show 1 ≤ p by omega)
    rw [ev_call]
    simp only [evs, ev_loc, ev_lit, ev_prim, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ, add_nat]
    rw [ev_equal (a := a &&& (1 <<< p)) (b := 0) (by steps) (by steps)]
    split
    · steps; rw [sieve_value (p + 1) n a (by omega)]
    · steps; rw [strike_value p (p * p) n a hp]; steps; rw [sieve_value (p + 1) n _ (by omega)]
  · steps
termination_by n - p

theorem fold_value (a h n : Nat) (hh : 0 < h) : program.value 4 [.nat a, .nat h, .nat n] = some (.nat (fold a h n)) := by
  rw [value_fold, body_fold, ev_less (a := h) (b := n) (by steps) (by steps), fold]
  split
  · next hn =>
    steps
    rw [repeat_value _ (h + h) n (by omega)]
    steps
    rw [fold_value _ (h + h) n (by omega), ite_eq_left ⟨hh, hn⟩, Nat.shiftLeft_eq, Nat.one_mul]
  · next hn => steps; rw [ite_eq_right (by omega)]
termination_by n - h

/-- What the program computes on a number: how many primes are below it. -/
theorem count_value (n : Nat) : program.value program.entry [.nat n] = some (.nat (primesBelow n).length) := by
  change program.value 0 [.nat n] = _
  rw [value_count, body_count]
  by_cases h : n < 2
  · rw [primesBelow_small (by omega)]
    simp [ev, primEvent, orderOf, order, evArms, evElse, h]
  · by_cases e : n = 2
    · rw [primesBelow_small (by omega)]
      simp [ev, primEvent, orderOf, order, evArms, evElse, e]
    · simp only [ev, evs, primEvent, orderOf, order, evArms, evElse, h, e, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ,
        ite_false, ite_true]
      have hs := sieve_value 2 n (2 ^ n - 4) (by decide)
      rw [Nat.shiftLeft_eq, Nat.one_mul, hs]
      simp only [Option.bind_some]
      rw [fold_value _ 1 n (by decide), count_primes (by omega)]

theorem other_value (v : Value) (hv : ∀ n, v ≠ .nat n) : program.value program.entry [v] = some .none := by
  change program.value 0 [v] = _
  rw [value_count, body_count]
  cases v with
  | nat n => exact absurd rfl (hv n)
  | tuple vs => simp [ev, primEvent, evArms, evElse, Value.none, option]
  | case c j w => simp [ev, primEvent, evArms, evElse, Value.none, option]

/-- Main theorem. Whatever the allowance and wherever it may be interrupted: a run on a number n that returns something returns
how many primes are below n; a run on anything else that returns something returns `option.0(⟨⟩)`. -/
theorem countRun (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (v : Value) (h : Runs program σ x k o) (hv : o.result = .returned v) :
    (∃ n, x = .nat n ∧ v = .nat (primesBelow n).length) ∨ ((∀ n, x ≠ .nat n) ∧ v = .case ⟨"option", 2⟩ 0 (.tuple [])) := by
  have h' := value_of_run h hv
  cases x with
  | nat n => rw [count_value] at h'; exact .inl ⟨n, rfl, (Option.some.inj h').symm⟩
  | tuple vs => rw [other_value _ (by simp)] at h'; exact .inr ⟨by simp, (Option.some.inj h').symm⟩
  | case c j w => rw [other_value _ (by simp)] at h'; exact .inr ⟨by simp, (Option.some.inj h').symm⟩

/-- And for every n there is a price for which the run gets there. -/
theorem countReturns (n : Nat) : ∃ p, Returns program (.nat n) (.nat (primesBelow n).length) p := returns_of_value (count_value n)
theorem entersCount (n : Nat) : program.enters none (.nat n) = true := by
  have h : program.enters none (.nat n) = program.enters none (.nat 0) := rfl
  rw [h]; decide +kernel
end LoomE4.ShelfCount
