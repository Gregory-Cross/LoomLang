import LoomE3.Admission
import LoomE3.Rules
/-
The greatest common divisor by subtraction, on a pair of naturals.

    gcd(p)  = g(get(p, 0), get(p, 1))
    g(a, b) = case compare(a, 0) of order { 1 => b ; else =>
              case compare(b, 0) of order { 1 => a ; else =>
              case compare(a, b) of order { 0 => g(a, sub(b, a)) ; 1 => a ; else => g(sub(a, b), b) } } }
-/
namespace LoomE3.Gcd

def at_ (o : String) : Site := ⟨"g", o⟩

/-- The innermost analysis. In the branches the binder of the payload stands before a and b. -/
def inner : Expr :=
  .caseOf (at_ "t3") (.prim (at_ "c3") .compare (.loc (at_ "a3") 0) (.loc (at_ "b3") 1)) order
    [(0, .call (at_ "r0") 1 [.loc (at_ "a4") 1, .prim (at_ "s0") .sub (.loc (at_ "b4") 2) (.loc (at_ "a5") 1)]),
     (1, .loc (at_ "a6") 1)]
    (some (.call (at_ "r2") 1 [.prim (at_ "s2") .sub (.loc (at_ "a7") 0) (.loc (at_ "b7") 1), .loc (at_ "b8") 1]))

def middle : Expr :=
  .caseOf (at_ "t2") (.prim (at_ "c2") .compare (.loc (at_ "b2") 1) (.lit (at_ "z2") (.nat 0))) order
    [(1, .loc (at_ "a2") 1)] (some inner)

def body : Expr :=
  .caseOf (at_ "t1") (.prim (at_ "c1") .compare (.loc (at_ "a1") 0) (.lit (at_ "z1") (.nat 0))) order
    [(1, .loc (at_ "b1") 2)] (some middle)

def entry : Expr :=
  .call ⟨"gcd", "call"⟩ 1
    [.get ⟨"gcd", "g0"⟩ (.loc ⟨"gcd", "p0"⟩ 0) (.lit ⟨"gcd", "i0"⟩ (.nat 0)),
     .get ⟨"gcd", "g1"⟩ (.loc ⟨"gcd", "p1"⟩ 0) (.lit ⟨"gcd", "i1"⟩ (.nat 1))]

def program : Program := ⟨[], [⟨"gcd", 1, .plain entry⟩, ⟨"g", 2, .plain body⟩], 0⟩

theorem admitted : program.admitted = true := by decide

def read : Pair := localQuote.price
def lit : Pair := literalQuote.price

/-- Exact price of the body on a and b. -/
def price (a b : Nat) : Pair :=
  read + lit + (compareQuote a 0).price +
  if a = 0 then read else
  read + lit + (compareQuote b 0).price +
  if b = 0 then read else
  read + read + (compareQuote a b).price +
  if a < b then read + (read + read + (subQuote b a).price) + callQuote.price + price a (b - a)
  else if a = b then read
  else read + read + (subQuote a b).price + read + callQuote.price + price (a - b) b
termination_by a + b

theorem orderOf_lt {x y : Nat} (h : x < y) : orderOf x y = .case order 0 .empty := by
  simp [orderOf, h]
theorem orderOf_eq (x : Nat) : orderOf x x = .case order 1 .empty := by simp [orderOf]
theorem orderOf_gt {x y : Nat} (h : y < x) : orderOf x y = .case order 2 .empty := by
  simp only [orderOf]; rw [ite_eq_right (by omega), ite_eq_right (by omega)]

theorem computes (a b : Nat) :
    Computes program [.nat a, .nat b] body (.nat (Nat.gcd a b)) (price a b) := by
  rw [price]
  have h₁ : Computes program [.nat a, .nat b]
      (.prim (at_ "c1") .compare (.loc (at_ "a1") 0) (.lit (at_ "z1") (.nat 0))) (orderOf a 0)
      (read + lit + (compareQuote a 0).price) := computes_compare (computes_loc rfl) computes_lit
  by_cases ha : a = 0
  · subst ha
    rw [Nat.gcd_zero_left, ite_eq_left rfl]
    exact computes_caseOf h₁ rfl (computes_loc rfl)
  rw [ite_eq_right ha]
  rw [orderOf_gt (Nat.pos_of_ne_zero ha)] at h₁
  refine computes_caseOf h₁ rfl ?_
  have h₂ : Computes program [.nat a, .nat b]
      (.prim (at_ "c2") .compare (.loc (at_ "b2") 1) (.lit (at_ "z2") (.nat 0))) (orderOf b 0)
      (read + lit + (compareQuote b 0).price) := computes_compare (computes_loc rfl) computes_lit
  by_cases hb : b = 0
  · subst hb
    rw [Nat.gcd_zero_right, ite_eq_left rfl]
    exact computes_caseOf h₂ rfl (computes_loc rfl)
  rw [ite_eq_right hb]
  rw [orderOf_gt (Nat.pos_of_ne_zero hb)] at h₂
  refine computes_caseOf h₂ rfl ?_
  have h₃ : Computes program [.nat a, .nat b]
      (.prim (at_ "c3") .compare (.loc (at_ "a3") 0) (.loc (at_ "b3") 1)) (orderOf a b)
      (read + read + (compareQuote a b).price) := computes_compare (computes_loc rfl) (computes_loc rfl)
  by_cases hlt : a < b
  · rw [ite_eq_left hlt]
    rw [orderOf_lt hlt] at h₃
    refine computes_caseOf h₃ rfl ?_
    have ih := computes a (b - a)
    rw [show Nat.gcd a (b - a) = Nat.gcd a b from Nat.gcd_sub_self_right (Nat.le_of_lt hlt)] at ih
    exact computes_call (obtains_two (computes_loc rfl) (computes_sub (computes_loc rfl) (computes_loc rfl)))
      rfl rfl ih
  rw [ite_eq_right hlt]
  by_cases heq : a = b
  · subst heq
    rw [Nat.gcd_self, ite_eq_left rfl]
    rw [orderOf_eq] at h₃
    exact computes_caseOf h₃ rfl (computes_loc rfl)
  rw [ite_eq_right heq]
  rw [orderOf_gt (show b < a by omega)] at h₃
  refine computes_caseOf h₃ rfl ?_
  have ih := computes (a - b) b
  rw [show Nat.gcd (a - b) b = Nat.gcd a b from Nat.gcd_sub_self_left (by omega)] at ih
  exact computes_call (obtains_two (computes_sub (computes_loc rfl) (computes_loc rfl)) (computes_loc rfl))
    rfl rfl ih
termination_by a + b

/-- Price of the entry's body: two selections, the call, and g. -/
def entryPrice (a b : Nat) : Pair :=
  read + lit + Quote.price (.known .getInside (2 + bits 0) 0) +
    (read + lit + Quote.price (.known .getInside (2 + bits 1) 0)) + callQuote.price + price a b

/-- On every pair of naturals the program returns their greatest common divisor, at an exact price. -/
theorem correct (a b : Nat) :
    Price program none (.tuple [.nat a, .nat b]) (entryQuote.price + entryPrice a b) ∧
    ∀ k o, Runs program none (.tuple [.nat a, .nat b]) k o → entryQuote.price + entryPrice a b ≤ k →
      o.result = .returned (.nat (Nat.gcd a b)) ∧ total o.trace = entryQuote.price + entryPrice a b := by
  refine program_returns rfl rfl ?_
  exact computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
    (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl (computes a b)

/-- The claim about every pair of naturals, with what happens below the price and with the checks before entry. -/
theorem solves : Solves program (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2]) (fun q => .nat (Nat.gcd q.1 q.2))
    (fun q => entryQuote.price + entryPrice q.1 q.2) :=
  ⟨⟨(0, 0)⟩, fun q => ⟨by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩,
    returns_of_price (correct q.1 q.2)⟩⟩

end LoomE3.Gcd
