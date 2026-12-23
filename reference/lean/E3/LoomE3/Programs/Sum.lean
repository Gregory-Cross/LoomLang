import LoomE3.Admission
import LoomE3.Rules
/-
The sum of the first n numbers.

    sum(n) = case compare(n, 0) of order { 1 => 0 ; else => add(n, sum(sub(n, 1))) }
-/
namespace LoomE3.Sum

def at_ (o : String) : Site := ⟨"sum", o⟩

def body : Expr :=
  .caseOf (at_ "test") (.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "z1") (.nat 0))) order
    [(1, .lit (at_ "z2") (.nat 0))]
    (some (.prim (at_ "add") .add (.loc (at_ "n2") 0)
      (.call (at_ "rec") 0 [.prim (at_ "sub") .sub (.loc (at_ "n3") 0) (.lit (at_ "one") (.nat 1))])))

def program : Program := ⟨[], [⟨"sum", 1, .plain body⟩], 0⟩

theorem admitted : program.admitted = true := by decide

/-- 0 + 1 + … + n. -/
def sumTo : Nat → Nat
  | 0 => 0
  | n + 1 => (n + 1) + sumTo n

theorem two_sumTo (n : Nat) : 2 * sumTo n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sumTo, Nat.mul_add, ih, ← Nat.add_mul, Nat.mul_comm, Nat.add_comm 2 n]

/-- Price of the test `compare(n, 0)` with its two reads. -/
def testPrice (n : Nat) : Pair := localQuote.price + literalQuote.price + (compareQuote n 0).price

/-- Exact price of the body on n. -/
def price : Nat → Pair
  | 0 => testPrice 0 + literalQuote.price
  | n + 1 => testPrice (n + 1) +
      (localQuote.price +
        (localQuote.price + literalQuote.price + (subQuote (n + 1) 1).price + callQuote.price + price n) +
        (addQuote (n + 1) (sumTo n)).price)

theorem computes (n : Nat) : Computes program [.nat n] body (.nat (sumTo n)) (price n) := by
  induction n with
  | zero => exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit
  | succ n ih =>
    exact computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl
      (computes_add (computes_loc rfl)
        (computes_call (obtains_one (computes_sub (computes_loc rfl) computes_lit)) rfl rfl ih))

/-- On every natural n the program returns 0 + 1 + … + n. Its exact price is `price n` and one unit of
work, and with every allowance that covers this price the run returns the sum. -/
theorem correct (n : Nat) :
    Price program none (.nat n) (entryQuote.price + price n) ∧
    ∀ k o, Runs program none (.nat n) k o → entryQuote.price + price n ≤ k →
      o.result = .returned (.nat (sumTo n)) ∧ total o.trace = entryQuote.price + price n :=
  program_returns rfl rfl (computes n)

/-- The claim about every natural, with what happens below the price and with the checks before entry. -/
theorem solves : Solves program .nat (fun n => .nat (sumTo n)) (fun n => entryQuote.price + price n) :=
  ⟨⟨0⟩, fun n => ⟨by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩,
    returns_of_price (correct n)⟩⟩

end LoomE3.Sum
