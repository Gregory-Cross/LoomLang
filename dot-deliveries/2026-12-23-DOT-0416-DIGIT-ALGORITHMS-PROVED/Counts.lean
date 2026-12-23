import Product
import Division
namespace Digit

theorem boolean_price (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool) (h : 1≤R) :
    (boolean f R x y).length ≤ R ∧
    booleanCount R (boolean f R x y).length = R+1 := by
  have hc : (boolean f R x y).length ≤ R := by
    simpa [Nat.max_eq_right h] using (boolean_room f R x y).2
  exact ⟨hc,boolean_count R _ hc⟩

theorem left_price (x y : List Bool) (hx : Canonical x) :
    y.length+1+(shl x y).length ≤ y.length+1+(x.length+value y) := by
  have ha := canonical_minwidth hx
  have h := (shl_room x y).2
  rw [Nat.max_eq_right (by omega : 1≤x.length+value y)] at h
  omega

theorem right_price (x y : List Bool) (hx : Canonical x) :
    y.length+(shr x y).length ≤ y.length+x.length := by
  have ha := canonical_minwidth hx
  have h := (shr_room x y).2
  have hc : max 1 (x.length-value y) ≤ x.length := by omega
  omega

theorem far_right (x y : List Bool) (hy : Canonical y)
    (hp : 0 < value y) (hf : x.length < 2^(y.length-1)) :
    shr x y = [false] := by
  have hl := canonical_positive_lower hy hp
  apply canonical_inj (shr_room x y).1 (by exact Or.inl rfl)
  have h : (shr x y).length ≤ 1 := by
    have hh := (shr_room x y).2
    rw [show x.length - value y = 0 by omega] at hh
    simpa using hh
  unfold shr
  rw [canon_value, show x.drop (value y) = [] by
    apply List.drop_eq_nil_of_le
    omega]
  rfl

def ones : List Bool → Nat
  | [] => 0
  | b::bs => bit b+ones bs
theorem ones_le (xs : List Bool) : ones xs ≤ xs.length := by
  induction xs with
  | nil => decide
  | cons b bs ih => simp [ones]; have h := bit_lt b; omega
def actualLongCount (B b : Nat) (qs : List Bool) :=
  2*(B + qs.length*(2*B+1)+B*ones qs+b)+3
theorem actual_long_bound (B b : Nat) (qs : List Bool) :
    actualLongCount B b qs ≤ 2*(B+qs.length*(3*B+1)+b)+3 := by
  have h := Nat.mul_le_mul_left B (ones_le qs)
  unfold actualLongCount
  have e : qs.length*(3*B+1) = qs.length*(2*B+1)+B*qs.length := by
    rw [show 3*B+1=2*B+1+B by omega,Nat.mul_add,Nat.mul_comm qs.length B]
  rw [e]; omega

theorem actual_long_price (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    actualLongCount (y.length+1) y.length (divPass x y).1 ≤
      2*(y.length+1)+2*(x.length-y.length+1)*(3*(y.length+1)+1)+2*y.length+3 := by
  have h := actual_long_bound (y.length+1) y.length (divPass x y).1
  have hlen : (divPass x y).1.length = x.length-y.length+1 := by
    unfold divPass
    rw [restore_len,take_len,Nat.min_eq_left (long_width x y hy hd hab).1]
    rfl
  rw [hlen] at h
  rw [Nat.mul_add,Nat.mul_add,←Nat.mul_assoc] at h
  exact h

-- Trial quotient bit 1, correcting down to 0 iff it would overshoot.
theorem guess_correction (s d : Nat) (b : Bool) (hs : s<d) :
    2*s+bit b < 2*d ∧
    (2*s+bit b < d ↔ (step s d b).1=false) ∧
    1 - bit (step s d b).1 ≤ 1 := by
  have hb := bit_lt b
  refine ⟨by omega,?_,by omega⟩
  unfold step
  by_cases h : d ≤ 2*s+bit b <;> simp [h] <;> omega
-- Conservative left reserve from operand widths only.
theorem left_width_reserve (x y : List Bool) (hx : Canonical x) :
    (shl x y).length ≤ x.length+2^y.length-1 := by
  have hv := value_lt y
  have h := left_price x y hx
  omega

theorem canonical_shift_zero (x y : List Bool) (hx : value x=0) :
    shl x y = [false] ∧ shr x y = [false] := by
  constructor
  · apply canonical_inj (shl_room x y).1 (Or.inl rfl)
    simp [shl_correct,hx,value,bit]
  · apply canonical_inj (shr_room x y).1 (Or.inl rfl)
    simp [shr_correct,hx,value,bit]
end Digit
