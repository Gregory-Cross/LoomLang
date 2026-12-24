import EuclidGenerated
import LoomE3.Programs.Gcd
open LoomE3
namespace Exercise

-- Greatest means common, and divisible by every common divisor.
def Greatest (a b g : Nat) : Prop :=
  g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g

-- The five lines of the exercise, with smaller sum on each call.
def rounds (a b : Nat) : Nat :=
  if a = 0 then b else if b = 0 then a else
  if a < b then rounds a (b-a) else if a = b then a
  else rounds (a-b) b
termination_by a+b

theorem roundsCorrect (a b : Nat) : rounds a b = Nat.gcd a b := by
  rw [rounds]
  -- Zero on either side leaves all divisors of the other side.
  by_cases ha : a = 0
  · simp [ha]
  rw [ite_eq_right ha]
  by_cases hb : b = 0
  · simp [hb]
  rw [ite_eq_right hb]
  -- Subtract the smaller number; the common divisors are unchanged.
  by_cases h : a < b
  · rw [ite_eq_left h, roundsCorrect a (b-a), Nat.gcd_sub_self_right (Nat.le_of_lt h)]
  rw [ite_eq_right h]
  -- Equal numbers already give their common divisor.
  by_cases e : a = b
  · simp [e]
  -- The other subtraction uses the same invariant.
  rw [ite_eq_right e, roundsCorrect (a-b) b, Nat.gcd_sub_self_left (by omega)]
termination_by a+b

-- The core library spells out the definition of greatest.
theorem greatest (a b : Nat) : Greatest a b (rounds a b) := by
  rw [roundsCorrect]
  exact ⟨Nat.gcd_dvd_left a b, Nat.gcd_dvd_right a b, fun _ ha hb => Nat.dvd_gcd ha hb⟩

-- Zero, including 0|0, satisfies the divisibility definition.
theorem zero : Greatest 0 0 0 := by simpa [rounds] using greatest 0 0

-- The generated graph is precisely the already proved E3 graph, not merely similar.
theorem sameProgram : Generated.program = Gcd.program := rfl

-- The full E3 run proof and exact price come from that graph's existing theorem.
def fullPrice (a b : Nat) : Pair := entryQuote.price + Gcd.entryPrice a b
theorem answer (a b : Nat) :
    Returns Generated.program (.tuple [.nat a, .nat b]) (.nat (rounds a b)) (fullPrice a b) := by
  rw [sameProgram, roundsCorrect]
  exact returns_of_price (Gcd.correct a b)

-- A returned answer under any schedule is the same value as the unmarked funded run.
theorem everyReturn {a b : Nat} {v : Value} {σ k o}
    (h : Runs Generated.program σ (.tuple [.nat a,.nat b]) k o)
    (hr : o.result = .returned v) :
    v = .nat (rounds a b) ∧ Greatest a b (rounds a b) := by
  obtain ⟨o', run', _, end', _⟩ := answer a b (fullPrice a b)
  have v' := value_of_run run' (end' ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  have hv := value_of_run h hr
  rw [hv] at v'
  exact ⟨Option.some.inj v', greatest a b⟩

#eval fullPrice 15 6
#print axioms greatest
#print axioms everyReturn
#print axioms answer
end Exercise
