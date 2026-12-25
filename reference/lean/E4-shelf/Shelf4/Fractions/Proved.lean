import Shelf4.Fractions.Library
/-
What the nine definitions for fractions of `data/fractions.json` return, in every program that has them and the ten for negative
numbers, wherever they stand in it (`Has`). The fractions are Lean's own, `Rat`: a numerator, a denominator that isn't 0, in lowest terms.
-/
namespace LoomE4.Fractions
open LoomE4.Signed (signed signed_stands Stands)

/-- The program P has the nineteen definitions, number i of them at place `at_ i`: the ten for negative numbers, then the nine for fractions. -/
def Has (P : Program) (at_ : Nat → Nat) : Prop :=
  Signed.Has P at_ ∧ ∀ i d, (library at_)[i]? = some d → P.defs[at_ (10 + i)]? = some d

/-- The one form of a fraction: ⟨numerator with its sign, denominator⟩, in lowest terms, the denominator above 0. -/
def fraction (x : Rat) : Value := .tuple [signed x.num, .nat x.den]

/-- v stands for x: it is ⟨numerator with its sign, denominator⟩ with a denominator above 0, in lowest terms or not, and a numerator 0 may
have either sign. `mkRat n d` is Lean's n/d. -/
def Means (v : Value) (x : Rat) : Prop := ∃ (s : Value) (n : Int) (d : Nat), v = .tuple [s, .nat d] ∧ Stands s n ∧ d ≠ 0 ∧ x = mkRat n d

/-- An answer that may be missing. -/
def answer : Option Value → Value
  | none => .none
  | some v => .case option 1 v

theorem fraction_means (x : Rat) : Means (fraction x) x := ⟨_, x.num, x.den, rfl, signed_stands _, x.den_nz, (Rat.mkRat_self x).symm⟩

/-- Two fractions are the same exactly if their forms are. -/
theorem fraction_inj {x y : Rat} (h : fraction x = fraction y) : x = y := by
  simp only [fraction, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at h
  exact Rat.ext (Signed.signed_inj h.1) h.2

section
variable {P : Program} {at_ : Nat → Nat}

theorem gcd_value (h : Has P at_) (a b : Nat) : P.value (at_ 10) [.nat a, .nat b] = some (.nat (Nat.gcd a b)) := by
  induction b using Nat.strongRecOn generalizing a with
  | _ b ih =>
    rw [value_plain (h.2 0 _ rfl) rfl, body_gcdNat]
    by_cases z : b = 0
    · simp [ev, evArms, primEvent, orderOf, order, z]
    · simp [ev, evs, evArms, evElse, primEvent, orderOf, order, divmodOf, getEvent, z, ih (a % b) (Nat.mod_lt a (Nat.pos_of_ne_zero z)) b]
      rw [Nat.gcd_comm a b, Nat.gcd_rec b a, Nat.gcd_comm]

/-- From any numerator and a denominator above 0 to lowest terms. -/
theorem normalize_value (h : Has P at_) {v : Value} {n : Int} (hv : Stands v n) {d : Nat} (hd : d ≠ 0) :
    P.value (at_ 11) [v, .nat d] = some (fraction (mkRat n d)) := by
  have hg : 0 < Nat.gcd n.natAbs d := Nat.gcd_pos_of_pos_right _ (Nat.pos_of_ne_zero hd)
  obtain ⟨q, r, hq, e, hr⟩ := Signed.divide_value h.1 hv hg
  rw [value_plain (h.2 1 _ rfl) rfl, body_normalizeFrac, fraction, Rat.num_mkRat, Rat.den_mkRat, ite_eq_right hd, ite_eq_right hd, Nat.gcd_comm d]
  have hq' : n / (Nat.gcd n.natAbs d : Int) = q := by
    generalize Nat.gcd n.natAbs d = g at *
    rw [e, Int.add_comm, Int.add_mul_ediv_right _ _ (by omega), Int.ediv_eq_zero_of_lt (by omega) (by omega), Int.zero_add]
  simp [ev, evs, primEvent, divmodOf, getEvent, Signed.abs_value h.1 hv, gcd_value h, hq, hq']

/-- From two whole numbers: their quotient, or no fraction if the second is 0. -/
theorem fromTwo_value (h : Has P at_) {v w : Value} {n d : Int} (hv : Stands v n) (hw : Stands w d) :
    P.value (at_ 12) [v, w] = some (answer (if d = 0 then none else some (fraction (n / d)))) := by
  rw [value_plain (h.2 2 _ rfl) rfl, body_fromTwo]
  have ha := Signed.abs_value h.1 hw
  by_cases z : d = 0
  · subst z; simp [ev, evs, evArms, primEvent, orderOf, order, ha, answer, option, Value.none, Value.empty]
  · have hz : d.natAbs ≠ 0 := by omega
    obtain ⟨k, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩ := hw
    · simp only [Signed.sign] at ha ⊢
      rw [Int.natAbs_natCast] at ha hz
      simp [ev, evs, evArms, evElse, primEvent, orderOf, order, ha, hz, answer, option, normalize_value h hv hz, Rat.mkRat_eq_div, Rat.intCast_natCast]
    · have e : (n / (-(k : Int) : Int) : Rat) = mkRat (-n) k := by
        rw [Rat.mkRat_eq_div, Rat.intCast_neg, Rat.intCast_neg, Rat.intCast_natCast]; grind
      simp only [Signed.sign] at ha ⊢
      rw [Int.natAbs_neg, Int.natAbs_natCast] at ha hz
      simp [ev, evs, evArms, evElse, primEvent, orderOf, order, ha, hz, answer, option, Signed.negate_value h.1 hv,
        normalize_value h (signed_stands (-n)) hz, ← e]

theorem add_value (h : Has P at_) {v w : Value} {x y : Rat} (hv : Means v x) (hw : Means w y) :
    P.value (at_ 13) [v, w] = some (fraction (x + y)) := by
  obtain ⟨s, n, d, rfl, hs, hd, rfl⟩ := hv; obtain ⟨t, m, e, rfl, ht, he, rfl⟩ := hw
  rw [value_plain (h.2 3 _ rfl) rfl, body_fracAdd, Rat.mkRat_add_mkRat _ _ hd he]
  simp [ev, evs, primEvent, getEvent, Signed.fromNat_value h.1, Signed.multiply_value h.1 hs (signed_stands _), Signed.multiply_value h.1 ht (signed_stands _),
    Signed.add_value h.1 (signed_stands _) (signed_stands _), normalize_value h (signed_stands _) (Nat.mul_ne_zero hd he)]

theorem subtract_value (h : Has P at_) {v w : Value} {x y : Rat} (hv : Means v x) (hw : Means w y) :
    P.value (at_ 14) [v, w] = some (fraction (x - y)) := by
  obtain ⟨t, m, e, rfl, ht, he, rfl⟩ := hw
  have hn : Means (.tuple [signed (-m), .nat e]) (-mkRat m e) := ⟨_, -m, e, rfl, signed_stands _, he, Rat.neg_mkRat m e⟩
  rw [value_plain (h.2 4 _ rfl) rfl, body_fracSub, Rat.sub_eq_add_neg]
  simp [ev, evs, getEvent, Signed.negate_value h.1 ht, add_value h hv hn]

theorem multiply_value (h : Has P at_) {v w : Value} {x y : Rat} (hv : Means v x) (hw : Means w y) :
    P.value (at_ 15) [v, w] = some (fraction (x * y)) := by
  obtain ⟨s, n, d, rfl, hs, hd, rfl⟩ := hv; obtain ⟨t, m, e, rfl, ht, he, rfl⟩ := hw
  rw [value_plain (h.2 5 _ rfl) rfl, body_fracMul, Rat.mkRat_mul_mkRat]
  simp [ev, evs, primEvent, getEvent, Signed.multiply_value h.1 hs ht, normalize_value h (signed_stands _) (Nat.mul_ne_zero hd he)]

/-- The quotient, or no fraction if the divisor is 0. -/
theorem divide_value (h : Has P at_) {v w : Value} {x y : Rat} (hv : Means v x) (hw : Means w y) :
    P.value (at_ 16) [v, w] = some (answer (if y = 0 then none else some (fraction (x / y)))) := by
  obtain ⟨s, n, d, rfl, hs, hd, rfl⟩ := hv; obtain ⟨t, m, e, rfl, ht, he, rfl⟩ := hw
  rw [value_plain (h.2 6 _ rfl) rfl, body_fracDiv]
  simp [ev, evs, getEvent, Signed.fromNat_value h.1, Signed.multiply_value h.1 hs (signed_stands _), Signed.multiply_value h.1 ht (signed_stands _),
    fromTwo_value h (signed_stands _) (signed_stands _)]
  have key : (((n * e : Int) : Rat) / ((m * d : Int) : Rat)) = mkRat n d / mkRat m e := by
    simp only [Rat.mkRat_eq_div, Rat.div_def, Rat.inv_mul_rev, Rat.inv_inv, Rat.intCast_mul, Rat.intCast_natCast]; grind
  rw [← key]
  by_cases z : m = 0
  · simp [z]
  · rw [ite_eq_right (Int.mul_ne_zero z (by omega)), ite_eq_right (by rwa [Rat.mkRat_eq_zero he]), Rat.intCast_mul, Rat.intCast_mul]

private theorem mkRat_lt {n m : Int} {d e : Nat} (hd : d ≠ 0) (he : e ≠ 0) : mkRat n d < mkRat m e ↔ n * e < m * d := by
  obtain ⟨k, hk, hn, hd'⟩ := Rat.mkRat_num_den hd (rfl : mkRat n d = ⟨_, _, (mkRat n d).den_nz, (mkRat n d).reduced⟩)
  obtain ⟨l, hl, hm, he'⟩ := Rat.mkRat_num_den he (rfl : mkRat m e = ⟨_, _, (mkRat m e).den_nz, (mkRat m e).reduced⟩)
  have a : n * e = (mkRat n d).num * (mkRat m e).den * (k * l : Nat) := by
    conv => lhs; rw [hn, he']
    simp only [Int.natCast_mul]; ac_rfl
  have b : m * d = (mkRat m e).num * (mkRat n d).den * (k * l : Nat) := by
    conv => lhs; rw [hm, hd']
    simp only [Int.natCast_mul]; ac_rfl
  rw [Rat.lt_iff, a, b]
  exact (Int.mul_lt_mul_right (by have := Nat.mul_pos (Nat.pos_of_ne_zero hk) (Nat.pos_of_ne_zero hl); omega)).symm

/-- order.0 for less, order.1 for equal, order.2 for greater. -/
theorem compare_value (h : Has P at_) {v w : Value} {x y : Rat} (hv : Means v x) (hw : Means w y) :
    P.value (at_ 17) [v, w] = some (.case order (if x < y then 0 else if x = y then 1 else 2) (.tuple [])) := by
  obtain ⟨s, n, d, rfl, hs, hd, rfl⟩ := hv; obtain ⟨t, m, e, rfl, ht, he, rfl⟩ := hw
  rw [value_plain (h.2 7 _ rfl) rfl, body_fracCmp]
  simp [ev, evs, getEvent, Signed.fromNat_value h.1, Signed.multiply_value h.1 hs (signed_stands _), Signed.multiply_value h.1 ht (signed_stands _), Signed.compare_value h.1,
    mkRat_lt hd he, Rat.mkRat_eq_iff hd he]

/-- The whole part q, the greatest whole number that isn't above x, and the rest x − q, which is from 0 to below 1. -/
theorem wholeRest_value (h : Has P at_) {v : Value} {x : Rat} (hv : Means v x) :
    P.value (at_ 18) [v] = some (.tuple [signed x.floor, fraction (x - x.floor)]) ∧ 0 ≤ x - x.floor ∧ x - x.floor < 1 := by
  obtain ⟨s, n, d, rfl, hs, hd, hx⟩ := hv
  have hd' : (d : Rat) ≠ 0 := by exact_mod_cast hd
  obtain ⟨q, r, hq, e, hr⟩ := Signed.divide_value h.1 hs (Nat.pos_of_ne_zero hd)
  have rest : x - q = mkRat r d := by
    rw [hx, Rat.mkRat_eq_div, Rat.mkRat_eq_div, e, Rat.intCast_add, Rat.intCast_mul, Rat.intCast_natCast]; grind
  have low : 0 ≤ x - q := by rw [rest, ← Rat.divInt_ofNat]; exact Rat.divInt_nonneg (by omega) (by omega)
  have high : x - q < 1 := by
    rw [rest, show (1 : Rat) = mkRat 1 1 from rfl, mkRat_lt hd (by decide)]; omega
  have hf : x.floor = q := by
    have a : q ≤ x.floor := Rat.le_floor_iff.2 (by grind)
    have b : x.floor < q + 1 := Rat.floor_lt_iff.2 (by rw [Rat.intCast_add]; grind)
    omega
  rw [hf]
  refine ⟨?_, low, high⟩
  rw [value_plain (h.2 8 _ rfl) rfl, body_wholeRest, rest]
  simp [ev, evs, getEvent, hq, Signed.fromNat_value h.1, normalize_value h (signed_stands _) hd]
end
end LoomE4.Fractions
