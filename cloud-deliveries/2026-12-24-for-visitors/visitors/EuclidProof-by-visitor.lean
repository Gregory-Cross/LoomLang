import EuclidGenerated
import Shelf.Reading
open LoomE3 Generated
namespace Euclid
set_option linter.unusedSimpArgs false

-- The loop: definition number 1 returns the greatest common divisor.
theorem loop (a b : Nat) :
    program.value 1 [.nat a, .nat b] = some (.nat (Nat.gcd a b)) := by
  induction h : a + b using Nat.strongRecOn generalizing a b with
  | ind n ih =>
    rw [euclid_value,body_euclid]
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order]
    by_cases ha : a = 0
    · simp [ha]
    by_cases hb : b = 0
    · simp [ha,hb]
    by_cases hlt : a < b
    · have h1 : ¬ b ≤ a := by omega
      have h2 : a ≠ b := by omega
      simp [ha,hb,hlt,h1,h2]
      rw [ih (a+(b-a)) (by omega) a (b-a) rfl, Nat.gcd_sub_self_right (by omega)]
    by_cases heq : a = b
    · subst heq
      simp [ha]
    have h1 : b ≤ a := by omega
    simp [ha,hb,hlt,heq,h1]
    rw [ih ((a-b)+b) (by omega) (a-b) b rfl, Nat.gcd_sub_self_left h1]

-- main takes the pair apart and calls the loop.
theorem valuePair (a b : Nat) :
    program.value 0 [.tuple [.nat a, .nat b]] = some (.nat (Nat.gcd a b)) := by
  rw [main_value,body_main]
  simp [ev,evs,evArms,evElse,primEvent,getEvent,orderOf,order,loop]

theorem euclidCorrect {a b v σ k o}
    (h : Runs program σ (.tuple [.nat a, .nat b]) k o) (hr : o.result=.returned v) :
    ∃ g, v = .nat g ∧ g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g := by
  have hv := value_of_run h hr
  rw [show program.entry=0 from rfl,valuePair] at hv
  exact ⟨Nat.gcd a b, (Option.some.inj hv).symm, Nat.gcd_dvd_left a b,
    Nat.gcd_dvd_right a b, fun _ ha hb => Nat.dvd_gcd ha hb⟩

-- On every pair some allowance is enough for a run to return.
theorem enough (a b : Nat) :
    ∃ p, Returns program (.tuple [.nat a, .nat b]) (.nat (Nat.gcd a b)) p :=
  returns_of_value (P:=program) (valuePair a b)

#print axioms euclidCorrect
#print axioms enough
end Euclid
