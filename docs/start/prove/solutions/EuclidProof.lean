import EuclidGenerated
import Shelf.Reading
open LoomE3 Generated
namespace Euclid
set_option linter.unusedSimpArgs false

-- First the body as an ordinary equation, all five lines at once.
theorem step (a b : Nat) : program.value 1 [.nat a, .nat b] =
    if a = 0 then some (.nat b) else if b = 0 then some (.nat a) else
    if a < b then program.value 1 [.nat a, .nat (b-a)] else if a = b then some (.nat a) else
    program.value 1 [.nat (a-b), .nat b] := by
  rw [euclid_value, body_euclid]
  by_cases ha : a = 0
  · simp [ev,evs,evArms,evElse,primEvent,orderOf,order,ha]
  by_cases hb : b = 0
  · simp [ev,evs,evArms,evElse,primEvent,orderOf,order,ha,hb]
  by_cases h : a < b
  · simp [ev,evs,evArms,evElse,primEvent,orderOf,order,ha,hb,h]
  by_cases e : a = b <;> simp [ev,evs,evArms,evElse,primEvent,orderOf,order,ha,hb,h,e]

-- The mathematics: a and b − a have the same common divisors as a and b. The sum of the two numbers falls with each call.
theorem valueNat (a b : Nat) : program.value 1 [.nat a, .nat b] = some (.nat (Nat.gcd a b)) := by
  induction hs : a+b using Nat.strongRecOn generalizing a b with
  | ind s ih =>
    rw [step]
    split
    · simp [*]
    split
    · simp [*]
    split
    · rw [ih (a+(b-a)) (by omega) a (b-a) rfl, Nat.gcd_sub_self_right (by omega)]
    split
    · simp [*]
    · rw [ih (a-b+b) (by omega) (a-b) b rfl, Nat.gcd_sub_self_left (by omega)]

-- main only takes the pair apart.
theorem valueMain (a b : Nat) : program.value 0 [.tuple [.nat a, .nat b]] = some (.nat (Nat.gcd a b)) := by
  rw [main_value, body_main]
  simp [ev,evs,getEvent,valueNat]

-- From the equation to runs, and what "greatest common divisor" means, written out.
theorem everyReturn {a b v σ k o} (h : Runs program σ (.tuple [.nat a, .nat b]) k o) (hr : o.result=.returned v) :
    ∃ g, v = .nat g ∧ g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g := by
  have hv := value_of_run h hr
  rw [show program.entry=0 from rfl, valueMain] at hv
  exact ⟨Nat.gcd a b, (Option.some.inj hv).symm, Nat.gcd_dvd_left a b, Nat.gcd_dvd_right a b, fun _ => Nat.dvd_gcd⟩

-- With enough allowance, and if nobody breaks the run off, it does return.
theorem enough (a b : Nat) : ∃ p, Returns program (.tuple [.nat a, .nat b]) (.nat (Nat.gcd a b)) p :=
  returns_of_value (P:=program) (valueMain a b)

#print axioms everyReturn
end Euclid
