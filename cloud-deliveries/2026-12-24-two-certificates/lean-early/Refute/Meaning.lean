import Init.Data.Nat.Power2.Bitwise
/-
What a yes of program 23 means, and why its steps are right. Nothing here speaks of Loom.
-/
namespace LoomE4.Refute

/-- A clause: digit v of the first number says that variable v stands in it, digit v of the second that "not v" does. -/
abbrev Clause := Nat × Nat

/-- The clause is true if each variable v has the value a v: one of its literals is. -/
def Holds (a : Nat → Bool) (c : Clause) : Prop :=
  (∃ v, c.1.testBit v = true ∧ a v = true) ∨ ∃ v, c.2.testBit v = true ∧ a v = false

/-- No choice of values makes every clause true. -/
def NoSolution (F : List Clause) : Prop := ¬ ∃ a : Nat → Bool, ∀ c, c ∈ F → Holds a c

/-- All literals of the clause ⟨p, q⟩ are false. -/
def AllFalse (a : Nat → Bool) (p q : Nat) : Prop :=
  (∀ v, p.testBit v = true → a v = false) ∧ ∀ v, q.testBit v = true → a v = true

theorem not_holds {a : Nat → Bool} {p q : Nat} : ¬ Holds a (p, q) ↔ AllFalse a p q := by
  simp only [Holds, AllFalse, not_or, not_exists, not_and, Bool.not_eq_true, Bool.not_eq_false]

/-- What is left of the digits d without those of p. -/
theorem left_bit (d p v : Nat) : (d ^^^ (d &&& p)).testBit v = (d.testBit v && !p.testBit v) := by
  simp only [Nat.testBit_xor, Nat.testBit_and]; cases d.testBit v <;> cases p.testBit v <;> rfl

/-- A number r with r and r − 1 = 0 has one digit 1 at most. -/
theorem one_bit {r v w : Nat} (h : r &&& (r - 1) = 0) (hv : r.testBit v = true) (hw : r.testBit w = true) : v = w := by
  have h0 : r ≠ 0 := by rintro rfl; simp at hv
  obtain ⟨k, rfl⟩ := (Nat.and_sub_one_eq_zero_iff_isPowerOfTwo h0).1 h
  rw [Nat.testBit_two_pow] at hv hw
  have hv := of_decide_eq_true hv; have hw := of_decide_eq_true hw
  omega

section
variable {a : Nat → Bool} {p q d e : Nat} (hf : AllFalse a p q) (hc : Holds a (d, e))
include hf hc

/-- A true clause has a literal that isn't among the false ones. -/
theorem some_left : (∃ v, (d ^^^ (d &&& p)).testBit v = true ∧ a v = true) ∨ ∃ v, (e ^^^ (e &&& q)).testBit v = true ∧ a v = false := by
  rcases hc with ⟨v, hv, ha⟩ | ⟨v, hv, ha⟩
  · refine .inl ⟨v, ?_, ha⟩
    rw [left_bit, hv]
    cases h : p.testBit v
    · rfl
    · rw [hf.1 v h] at ha; cases ha
  · refine .inr ⟨v, ?_, ha⟩
    rw [left_bit, hv]
    cases h : q.testBit v
    · rfl
    · rw [hf.2 v h] at ha; cases ha

theorem conflict (h : d ^^^ (d &&& p) = 0) (h' : e ^^^ (e &&& q) = 0) : False := by
  rcases some_left hf hc with ⟨v, hv, _⟩ | ⟨v, hv, _⟩
  · rw [h, Nat.zero_testBit] at hv; cases hv
  · rw [h', Nat.zero_testBit] at hv; cases hv

/-- If one literal at most is left and it is a variable, that variable is true. -/
theorem forced_true (h : (d ^^^ (d &&& p)) &&& (d ^^^ (d &&& p)) - 1 = 0) (h' : e ^^^ (e &&& q) = 0) : AllFalse a p (q ||| (d ^^^ (d &&& p))) := by
  refine ⟨hf.1, fun v hv => ?_⟩
  rw [Nat.testBit_or, Bool.or_eq_true] at hv
  rcases hv with hv | hv
  · exact hf.2 v hv
  · rcases some_left hf hc with ⟨w, hw, ha⟩ | ⟨w, hw, _⟩
    · rw [one_bit h hv hw]; exact ha
    · rw [h', Nat.zero_testBit] at hw; cases hw

theorem forced_false (h : d ^^^ (d &&& p) = 0) (h' : (e ^^^ (e &&& q)) &&& (e ^^^ (e &&& q)) - 1 = 0) : AllFalse a (p ||| (e ^^^ (e &&& q))) q := by
  refine ⟨fun v hv => ?_, hf.2⟩
  rw [Nat.testBit_or, Bool.or_eq_true] at hv
  rcases hv with hv | hv
  · exact hf.1 v hv
  · rcases some_left hf hc with ⟨w, hw, _⟩ | ⟨w, hw, ha⟩
    · rw [h, Nat.zero_testBit] at hw; cases hw
    · rw [one_bit h' hv hw]; exact ha
end
end LoomE4.Refute
