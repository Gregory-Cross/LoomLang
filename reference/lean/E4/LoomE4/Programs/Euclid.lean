import LoomE4.Programs.Gcd
/-
The greatest common divisor by division, on a pair of naturals. `Gcd.lean` finds the same number by subtraction.

    euclid(p) = e(get(p, 0), get(p, 1))
    e(a, b)   = case compare(b, 0) of order { 1 => a ; else => e(b, get(divmod(a, b), 1)) }
-/
namespace LoomE4.Euclid
open Gcd (read lit orderOf_eq orderOf_gt)

def at_ (o : String) : Site := ⟨"e", o⟩

def body : Expr :=
  .caseOf (at_ "t") (.prim (at_ "c") .compare (.loc (at_ "b1") 1) (.lit (at_ "z") (.nat 0))) order
    [(1, .loc (at_ "a1") 1)]
    (some (.call (at_ "again") 1 [.loc (at_ "b2") 1,
      .get (at_ "rest") (.prim (at_ "div") .divmod (.loc (at_ "a2") 0) (.loc (at_ "b3") 1)) (.lit (at_ "one") (.nat 1))]))

def entry : Expr :=
  .call ⟨"euclid", "call"⟩ 1
    [.get ⟨"euclid", "g0"⟩ (.loc ⟨"euclid", "p0"⟩ 0) (.lit ⟨"euclid", "i0"⟩ (.nat 0)),
     .get ⟨"euclid", "g1"⟩ (.loc ⟨"euclid", "p1"⟩ 0) (.lit ⟨"euclid", "i1"⟩ (.nat 1))]

def program : Program := ⟨[], [⟨"euclid", 1, .plain entry⟩, ⟨"e", 2, .plain body⟩], 0⟩

/-- Exact price of the body on a and b. -/
def price (a b : Nat) : Pair :=
  read + lit + (compareQuote b 0).price +
  if _ : b = 0 then read else
  read + (read + read + (divmodQuote a b).price + lit + Quote.price (.known .getInside (2 + bits 1) 0)) + callQuote.price + price b (a % b)
termination_by b
decreasing_by exact Nat.mod_lt _ (by omega)

theorem computes (a b : Nat) : Computes program [.nat a, .nat b] body (.nat (Nat.gcd a b)) (price a b) := by
  rw [price]
  have h : Computes program [.nat a, .nat b] (.prim (at_ "c") .compare (.loc (at_ "b1") 1) (.lit (at_ "z") (.nat 0))) (orderOf b 0)
      (read + lit + (compareQuote b 0).price) := computes_compare (computes_loc rfl) computes_lit
  by_cases hb : b = 0
  · subst hb
    rw [Nat.gcd_zero_right, dite_eq_left rfl]
    exact computes_caseOf h rfl (computes_loc rfl)
  rw [dite_eq_right hb]
  rw [orderOf_gt (Nat.pos_of_ne_zero hb)] at h
  refine computes_caseOf h rfl ?_
  have ih := computes b (a % b)
  rw [show Nat.gcd b (a % b) = Nat.gcd a b by rw [Nat.gcd_comm a b, Nat.gcd_rec b a, Nat.gcd_comm]] at ih
  exact computes_call (obtains_two (computes_loc rfl)
    (computes_get_inside (computes_divmod (computes_loc rfl) (computes_loc rfl)) computes_lit rfl)) rfl rfl ih
termination_by b
decreasing_by exact Nat.mod_lt _ (by omega)

/-- Exact price of the run: the entry, two selections, the call, and e. -/
def fullPrice (a b : Nat) : Pair :=
  entryQuote.price + (read + lit + Quote.price (.known .getInside (2 + bits 0) 0) +
    (read + lit + Quote.price (.known .getInside (2 + bits 1) 0)) + callQuote.price + price a b)

/-- THEOREM. On every pair of naturals, zeros included, the program returns the greatest common divisor, at exactly this price. -/
theorem solves : Solves program (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2]) (fun q => .nat (Nat.gcd q.1 q.2))
    (fun q => fullPrice q.1 q.2) :=
  ⟨⟨(0, 0)⟩, fun q => ⟨by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨by decide, rfl⟩, by decide⟩, rfl⟩,
    program_returns_whole rfl rfl (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl (computes q.1 q.2))⟩⟩

end LoomE4.Euclid
