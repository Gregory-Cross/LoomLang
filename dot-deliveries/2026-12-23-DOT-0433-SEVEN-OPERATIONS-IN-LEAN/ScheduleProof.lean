import SchedulePrice
import Prices
namespace LoomSchedule
open Digit

-- SOURCE: same SchedulePrice.lean bytes are imported by the Lean 4.34 E4 transaction.
-- Count proofs here are on canonical digit-list algorithms, not C-machine instructions.
theorem width_canonical (xs : List Bool) (h : Canonical xs) : width (value xs) = xs.length := by
  by_cases hz : xs = [false]
  · subst xs; decide
  · have hn : xs ≠ [] ∧ Normal xs := by rcases h with hh|hh; contradiction; exact hh
    have hp := normal_positive hn.2 hn.1
    have hu : (value xs).log2 < xs.length := (Nat.log2_lt (by omega)).mpr (value_lt xs)
    have hl : xs.length-1 ≤ (value xs).log2 := by
      by_cases hh : xs.length-1 ≤ (value xs).log2
      · exact hh
      · have ht : (value xs).log2 < xs.length-1 := by omega
        have ht' := (Nat.log2_lt (by omega : value xs ≠ 0)).mp ht
        exact False.elim ((Nat.not_lt_of_ge (normal_lower hn.2 hn.1)) ht')
    have hm := canonical_minwidth h
    unfold width; omega

theorem mul_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    mathematical .mul (value x) (value y) =
      .natural (value (ColumnCount.cTwoPass x y).1) ∧
    (ColumnCount.cTwoPass x y).2 ≤ gamma .grouped .mul (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx, width_canonical y hy]
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  constructor
  · rw [ColumnCount.cTwoPass_correct x y (by omega), product_correct];rfl
  · rw [ColumnCount.cTwoPass_price x y (by omega)]; simp [ColumnCount.price,gamma,room]

theorem and_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) (p : Policy) :
    mathematical .band (value x) (value y) = .natural (value (andRun x y).1) ∧
    runCount (andRun x y) ≤ gamma p .band (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h := and_run x y hx hy
  constructor
  · rw [h.1,band_correct];rfl
  · cases p
    · simpa [gamma,room,gammaTight] using Nat.le_of_eq h.2.1
    · simpa [gamma,room,gammaDraft] using h.2.2
theorem or_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) (p : Policy) :
    mathematical .bor (value x) (value y) = .natural (value (orRun x y).1) ∧
    runCount (orRun x y) ≤ gamma p .bor (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h := or_run x y hx hy
  constructor
  · rw [h.1,bor_correct];rfl
  · cases p
    · simpa [gamma,room,gammaTight] using Nat.le_of_eq h.2.1
    · simpa [gamma,room,gammaDraft] using h.2.2
theorem xor_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) (p : Policy) :
    mathematical .bxor (value x) (value y) = .natural (value (xorRun x y).1) ∧
    runCount (xorRun x y) ≤ gamma p .bxor (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h := xor_run x y hx hy
  constructor
  · rw [h.1,bxor_correct];rfl
  · cases p
    · simpa [gamma,room,gammaTight] using Nat.le_of_eq h.2.1
    · simpa [gamma,room,gammaDraft] using h.2.2

theorem shl_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    mathematical .shl (value x) (value y) = .natural (value (leftRun x y).1) ∧
    (leftRun x y).2.length ≤ gamma .grouped .shl (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h := left_run x y hx
  constructor
  · rw [h.1,shl_correct];rfl
  · simpa [gamma,room,leftGamma,leftReserve] using h.2.2.2

theorem shr_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    mathematical .shr (value x) (value y) = .natural (value (rightRun x y).1) ∧
    (rightRun x y).2.length ≤ gamma .grouped .shr (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h := right_run x y hx hy
  constructor
  · rw [h.1,shr_correct];rfl
  · have ha:=canonical_minwidth hx
    have hb:=canonical_minwidth hy
    have e := PriceRows.far_header x.length y.length (by omega) hb
    have e' : (x.length < 2^(y.length-1)) ↔ width x.length < y.length := e
    by_cases hf : x.length < 2^(y.length-1)
    · have hh := e'.mp hf
      simpa [gamma,room,rightGamma,hf,hh] using h.2.2
    · have hh : ¬width x.length<y.length := fun hr => hf (e'.mpr hr)
      simpa [gamma,room,rightGamma,rightReserve,hf,hh,low,lowAmount] using h.2.2

theorem div_values (x y : List Bool) (hy : Canonical y) (hd : 0 < value y) :
    value (Digit.divmod x y).1 = value x / value y ∧
    value (Digit.divmod x y).2 = value x % value y := by
  have h := Digit.euclidean x y hy hd
  constructor
  · have t : (value y * value (Digit.divmod x y).1 + value (Digit.divmod x y).2) / value y = value (Digit.divmod x y).1 := by
      rw [Nat.mul_add_div hd,Nat.div_eq_of_lt h.2,Nat.add_zero]
    rw [←h.1] at t
    exact t.symm
  · have t : (value y * value (Digit.divmod x y).1 + value (Digit.divmod x y).2) % value y = value (Digit.divmod x y).2 := by
      rw [Nat.mul_add_mod,Nat.mod_eq_of_lt h.2]
    rw [←h.1] at t
    exact t.symm

theorem div_long_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (hd : 0 < value y) (hab : y.length ≤ x.length) :
    mathematical .divmod (value x) (value y) =
      .pair (value (CountedDivision.longRun x y).1.1) (value (CountedDivision.longRun x y).1.2) ∧
    (CountedDivision.longRun x y).2 ≤ gamma .grouped .divmod (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  constructor
  · rw [CountedDivision.long_result x y hy hd hab,(div_values x y hy hd).1,(div_values x y hy hd).2]; rfl
  · simpa [gamma,room,show ¬x.length<y.length by omega,CountedDivision.priceLong] using CountedDivision.long_price x y hy hd hab

theorem div_short_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (hd : 0 < value y) (hab : x.length < y.length) :
    mathematical .divmod (value x) (value y) =
      .pair (value (CountedDivision.shortRun x).1.1) (value (CountedDivision.shortRun x).1.2) ∧
    (CountedDivision.shortRun x).2 ≤ gamma .grouped .divmod (width (value x)) (width (value y)) false := by
  rw [width_canonical x hx,width_canonical y hy]
  have h:=CountedDivision.short_route x y hd hab
  constructor
  · rw [h.1,(div_values x y hy hd).1,(div_values x y hy hd).2];rfl
  · simpa [gamma,room,hab,CountedDivision.priceShort] using h.2.2

theorem div_zero_value_count (x y : List Bool) (hx : Canonical x) (hy : Canonical y) (hz : value y = 0) :
    mathematical .divmod (value x) (value y) =
      .pair (value (CountedDivision.zeroRun x).1.1) (value (CountedDivision.zeroRun x).1.2) ∧
    (CountedDivision.zeroRun x).2 ≤ gamma .grouped .divmod (width (value x)) (width (value y)) true := by
  rw [width_canonical x hx,width_canonical y hy,hz]
  simp [mathematical,CountedDivision.zeroRun,value,bit,gamma,room]

theorem division_law (x y : Nat) (h : y > 0) :
  x=y*(x/y)+x%y ∧ x%y<y := ⟨(Nat.div_add_mod x y).symm,Nat.mod_lt x h⟩

theorem zero_law (x : Nat) : mathematical .divmod x 0 = .pair 0 x := by simp [mathematical]

#print axioms width_canonical
#print axioms mul_value_count
#print axioms and_value_count
#print axioms or_value_count
#print axioms xor_value_count
#print axioms shl_value_count
#print axioms shr_value_count
#print axioms div_values
#print axioms div_long_value_count
#print axioms div_short_value_count
#print axioms div_zero_value_count
#print axioms division_law
#print axioms zero_law
end LoomSchedule
