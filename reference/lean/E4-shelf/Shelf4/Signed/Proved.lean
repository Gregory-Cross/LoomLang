import Shelf4.Signed.Library
/-
What the ten definitions of `data/signed.json` return, in every program that has them, wherever they stand in it (`Has`).
A whole number z of any sign is written `signed z`. `Stands v z` also lets in minus zero, the one other way to write a whole number.
-/
namespace LoomE4.Signed

/-- The program P has the ten definitions, number i of them at place `at_ i`. -/
def Has (P : Program) (at_ : Nat → Nat) : Prop := ∀ i d, (library at_)[i]? = some d → P.defs[at_ i]? = some d

def sign : Choice := ⟨"signed", 2⟩

/-- The one form of a whole number: signed.0(n) for n ≥ 0, and signed.1(n) for −n < 0. -/
def signed (z : Int) : Value := if z < 0 then .case sign 1 (.nat z.natAbs) else .case sign 0 (.nat z.natAbs)

/-- v stands for z: it is signed.0(n) and z = n, or signed.1(n) and z = −n. Here n may be 0 in both. -/
def Stands (v : Value) (z : Int) : Prop := ∃ n : Nat, v = .case sign 0 (.nat n) ∧ z = n ∨ v = .case sign 1 (.nat n) ∧ z = -n

/-- Minus zero, which the library never makes. -/
def minusZero : Value := .case sign 1 (.nat 0)

theorem signed_stands (z : Int) : Stands (signed z) z := by
  unfold signed; split
  · exact ⟨z.natAbs, .inr ⟨rfl, by omega⟩⟩
  · exact ⟨z.natAbs, .inl ⟨rfl, by omega⟩⟩

theorem signed_nat (n : Nat) : signed n = .case sign 0 (.nat n) := by simp [signed, show ¬ (n : Int) < 0 by omega]
theorem signed_neg {n : Nat} (h : 0 < n) : signed (-n) = .case sign 1 (.nat n) := by simp [signed, h]

/-- What stands for a whole number is its one form, or minus zero. -/
theorem stands_iff (v : Value) (z : Int) : Stands v z ↔ v = signed z ∨ v = minusZero ∧ z = 0 := by
  constructor
  · rintro ⟨n, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩
    · exact .inl (signed_nat n).symm
    · by_cases h : 0 < n
      · exact .inl (signed_neg h).symm
      · obtain rfl : n = 0 := by omega
        exact .inr ⟨rfl, rfl⟩
  · rintro (rfl | ⟨rfl, rfl⟩)
    · exact signed_stands z
    · exact ⟨0, .inr ⟨rfl, rfl⟩⟩

/-- Two numbers are the same exactly if their forms are. -/
theorem signed_inj {x y : Int} (h : signed x = signed y) : x = y := by
  unfold signed at h; split at h <;> split at h <;> simp at h <;> omega

section
variable {P : Program} {at_ : Nat → Nat}

theorem fromNat_value (h : Has P at_) (n : Nat) : P.value (at_ 0) [.nat n] = some (signed n) := by
  rw [value_plain (h 0 _ rfl) rfl, body_fromNat, signed_nat]; rfl

theorem negative_value (h : Has P at_) (n : Nat) : P.value (at_ 1) [.nat n] = some (signed (-n)) := by
  rw [value_plain (h 1 _ rfl) rfl, body_negative]
  cases n with
  | zero => rfl
  | succ n => rw [signed_neg (Nat.succ_pos n)]; simp [ev, evArms, evElse, primEvent, orderOf, order, sign]

theorem negate_value (h : Has P at_) {v : Value} {x : Int} (hv : Stands v x) : P.value (at_ 2) [v] = some (signed (-x)) := by
  rw [value_plain (h 2 _ rfl) rfl, body_negate]
  obtain ⟨n, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hv <;> simp [ev, evs, evArms, sign, fromNat_value h, negative_value h]

theorem abs_value (h : Has P at_) {v : Value} {x : Int} (hv : Stands v x) : P.value (at_ 3) [v] = some (.nat x.natAbs) := by
  rw [value_plain (h 3 _ rfl) rfl, body_abs]
  obtain ⟨n, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hv <;> simp [ev, evArms, sign]

theorem difference_value (h : Has P at_) (a b : Nat) : P.value (at_ 4) [.nat a, .nat b] = some (signed (a - b)) := by
  rw [value_plain (h 4 _ rfl) rfl, body_difference]
  by_cases hab : a < b
  · simp [ev, evs, evArms, primEvent, orderOf, order, hab, negative_value h]
    congr 1; omega
  · by_cases e : a = b <;> simp [ev, evs, evArms, evElse, primEvent, orderOf, order, hab, e, fromNat_value h]
    congr 1; omega

theorem add_value (h : Has P at_) {v w : Value} {x y : Int} (hv : Stands v x) (hw : Stands w y) :
    P.value (at_ 5) [v, w] = some (signed (x + y)) := by
  rw [value_plain (h 5 _ rfl) rfl, body_add]
  obtain ⟨a, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hv <;> obtain ⟨b, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hw <;>
    simp [ev, evs, evArms, primEvent, sign, fromNat_value h, negative_value h, difference_value h] <;> congr 1 <;> omega

theorem subtract_value (h : Has P at_) {v w : Value} {x y : Int} (hv : Stands v x) (hw : Stands w y) :
    P.value (at_ 6) [v, w] = some (signed (x - y)) := by
  rw [value_plain (h 6 _ rfl) rfl, body_subtract]
  simp [ev, evs, negate_value h hw, add_value h hv (signed_stands (-y))]
  congr 1

theorem multiply_value (h : Has P at_) {v w : Value} {x y : Int} (hv : Stands v x) (hw : Stands w y) :
    P.value (at_ 7) [v, w] = some (signed (x * y)) := by
  rw [value_plain (h 7 _ rfl) rfl, body_multiply]
  obtain ⟨a, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hv <;> obtain ⟨b, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hw <;>
    simp [ev, evs, evArms, primEvent, sign, fromNat_value h, negative_value h, Int.neg_mul, Int.mul_neg]

/-- order.0 for less, order.1 for equal, order.2 for greater. Only for the one form: see `compare_minusZero`. -/
theorem compare_value (h : Has P at_) (x y : Int) :
    P.value (at_ 8) [signed x, signed y] = some (.case order (if x < y then 0 else if x = y then 1 else 2) (.tuple [])) := by
  rw [value_plain (h 8 _ rfl) rfl, body_compare]
  unfold signed
  by_cases hx : x < 0 <;> by_cases hy : y < 0 <;> simp only [hx, hy, ite_true, ite_false]
  · by_cases l : x < y
    · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, l, show y.natAbs < x.natAbs by omega]
    · by_cases e : x = y
      · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, e]
      · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, l, e, show ¬ y.natAbs < x.natAbs by omega, show y.natAbs ≠ x.natAbs by omega]
  · simp [ev, evArms, sign, order, show x < y by omega]
  · simp [ev, evArms, sign, order, show ¬ x < y by omega, show x ≠ y by omega]
  · by_cases l : x < y
    · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, l, show x.natAbs < y.natAbs by omega]
    · by_cases e : x = y
      · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, e]
      · simp [ev, evArms, primEvent, orderOf, Value.empty, sign, l, e, show ¬ x.natAbs < y.natAbs by omega, show x.natAbs ≠ y.natAbs by omega]

/-- The one definition that minus zero misleads: it is called less than zero. -/
theorem compare_minusZero (h : Has P at_) : P.value (at_ 8) [minusZero, signed 0] = some (.case order 0 (.tuple [])) := by
  rw [value_plain (h 8 _ rfl) rfl, body_compare]; rfl

/-- The quotient q and the remainder r of x by d > 0: x = q · d + r and 0 ≤ r < d. -/
theorem divide_value (h : Has P at_) {v : Value} {x : Int} (hv : Stands v x) {d : Nat} (hd : 0 < d) :
    ∃ (q : Int) (r : Nat), P.value (at_ 9) [v, .nat d] = some (.tuple [signed q, .nat r]) ∧ x = q * d + r ∧ r < d := by
  rw [value_plain (h 9 _ rfl) rfl, body_dividePositive]
  obtain ⟨n, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hv
  all_goals
    have hm : (n : Int) = (n / d : Nat) * (d : Int) + (n % d : Nat) := by
      have := Nat.div_add_mod n d; rw [Nat.mul_comm] at this; exact_mod_cast this.symm
    have hr := Nat.mod_lt n hd
  · exact ⟨(n / d : Nat), n % d, by simp [ev, evs, evArms, primEvent, divmodOf, getEvent, sign, fromNat_value h], hm, hr⟩
  · by_cases z : n % d = 0
    · refine ⟨-(n / d : Nat), 0, ?_, by rw [z] at hm; rw [Int.neg_mul]; omega, hd⟩
      simp [ev, evs, evArms, evElse, primEvent, divmodOf, getEvent, sign, orderOf, order, z, negative_value h]
    · refine ⟨-((n / d + 1 : Nat) : Int), d - n % d, ?_, ?_, by omega⟩
      · simp [ev, evs, evArms, evElse, primEvent, divmodOf, getEvent, sign, orderOf, order, z, negative_value h]
      · rw [Int.neg_mul, Int.natCast_add, Int.add_mul]; omega
end
end LoomE4.Signed
