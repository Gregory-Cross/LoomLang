import GcdGenerated
/- The sketch for a better worked example: a certificate that g is the greatest common divisor of a and b. -/
namespace Gcd
open LoomE4

def yes : Value := .case ⟨"truth", 2⟩ 1 (.tuple [])
def no : Value := .case ⟨"truth", 2⟩ 0 (.tuple [])
def input (a b g u v s t : Nat) : Value := .tuple [.nat a, .nat b, .nat g, .nat u, .nat v, .nat s, .nat t]

/-- What the program does with seven numbers. -/
theorem value (a b g u v s t : Nat) : program.value 0 [input a b g u v s t] =
    some (if a = g * u ∧ b = g * v ∧ s * a = g + t * b then yes else no) := by
  rw [main_value, body_main]
  read
  simp only [input, getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ]
  rw [check_value, body_check]
  read
  simp only [primEvent, cmp_nat]
  by_cases h1 : a = g * u
  · by_cases h2 : b = g * v
    · by_cases h3 : s * a = g + t * b
      · simp [← h1, ← h2, h3, yes]
      · by_cases h4 : s * a < g + t * b <;> simp [← h1, ← h2, h3, h4, no]
    · by_cases h4 : b < g * v <;> simp [← h1, h2, h4, no]
  · by_cases h4 : a < g * u <;> simp [h1, h4, no]

/-- The mathematics, one line: what divides a and b divides s·a − t·b, and that is g. -/
theorem largest {a b g s t d : Nat} (h : s * a = g + t * b) (ha : d ∣ a) (hb : d ∣ b) : d ∣ g :=
  (Nat.dvd_add_left (Nat.dvd_trans hb (Nat.dvd_mul_left b t))).1 (h ▸ Nat.dvd_trans ha (Nat.dvd_mul_left a s))

/-- **If any run returns yes, g divides a and b, and every number that divides both divides g.** -/
theorem yesRun {a b g u v s t : Nat} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs program σ (input a b g u v s t) k o)
    (hy : o.result = .returned yes) : g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g := by
  have hv := (value_of_run h hy).symm.trans (value a b g u v s t)
  by_cases hc : a = g * u ∧ b = g * v ∧ s * a = g + t * b
  · obtain ⟨h1, h2, h3⟩ := hc
    exact ⟨⟨u, h1⟩, ⟨v, h2⟩, fun d ha hb => largest h3 ha hb⟩
  · rw [ite_eq_right hc] at hv; exact absurd hv (by simp [yes, no])

/-- And some run does return yes on 1071, 462 and 21. -/
example : ∃ p, Returns program (input 1071 462 21 51 22 19 44) yes p := returns_of_value ((value ..).trans (by simp))

end Gcd
#print axioms Gcd.yesRun
