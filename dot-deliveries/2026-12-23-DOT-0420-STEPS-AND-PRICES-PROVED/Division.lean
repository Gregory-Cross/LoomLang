import BitDigits
namespace Digit
theorem normal_lower {xs : List Bool} (hn : Normal xs) (hne : xs ≠ []) :
    2^(xs.length-1) ≤ value xs := by
  induction hn with
  | nil => contradiction
  | last => decide
  | cons b c cs ht ih =>
    have hl := ih (by simp)
    simp only [List.length_cons] at hl ⊢
    rw [show cs.length + 1 + 1 - 1 = cs.length + 1 by omega, Nat.pow_succ]
    simp only [show cs.length+1-1=cs.length by omega] at hl
    change _ ≤ bit b + 2*value (c::cs)
    omega

theorem normal_positive {xs : List Bool} (hn : Normal xs) (hne : xs ≠ []) :
    0 < value xs := by
  have h := normal_lower hn hne
  have hh := Nat.two_pow_pos (xs.length-1)
  omega

theorem canonical_minwidth {xs : List Bool} (hc : Canonical xs) :
    1 ≤ xs.length := by
  cases hc with
  | inl hz => subst xs; decide
  | inr hh =>
    cases xs with
    | nil => exact False.elim (hh.1 rfl)
    | cons b bs => simp

theorem canonical_positive_lower {xs : List Bool} (hc : Canonical xs) (hp : 0<value xs) :
    2^(xs.length-1) ≤ value xs := by
  cases hc with
  | inl hz => subst xs; simp [value,bit] at hp
  | inr h => exact normal_lower h.2 h.1

theorem normal_inj {xs ys : List Bool} (hx : Normal xs) (hy : Normal ys)
    (hv : value xs = value ys) : xs = ys := by
  induction hx generalizing ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons b bs =>
      have h := normal_positive hy (by simp)
      change 0 = value (b::bs) at hv; omega
  | last =>
    cases hy with
    | nil => simp [value,bit] at hv
    | last => rfl
    | cons b c cs ht =>
      have h := normal_positive ht (by simp)
      simp [value,bit] at hv h
      omega
  | cons a b bs ht ih =>
    cases hy with
    | nil =>
      have h := normal_positive ht (by simp)
      simp [value] at hv h; omega
    | last =>
      have h := normal_positive ht (by simp)
      simp [value,bit] at hv h; omega
    | cons c d ds hu =>
      change bit a + 2*value (b::bs) = bit c + 2*value (d::ds) at hv
      have hab : bit a = bit c := by
        have ha := bit_lt a
        have hc := bit_lt c
        omega
      have hhead : a = c := by cases a <;> cases c <;> simp [bit] at hab ⊢
      have htail : b::bs = d::ds := ih hu (by omega)
      rw [hhead,htail]

theorem canonical_inj {xs ys : List Bool} (hx : Canonical xs) (hy : Canonical ys)
    (hv : value xs = value ys) : xs = ys := by
  cases hx with
  | inl h =>
    subst xs
    cases hy with
    | inl h => exact h.symm
    | inr h =>
      have hp := normal_positive h.2 h.1
      simp [value,bit] at hv; omega
  | inr h =>
    cases hy with
    | inl hy =>
      subst ys
      have hp := normal_positive h.2 h.1
      simp [value,bit] at hv; omega
    | inr hy => exact normal_inj h.2 hy.2 hv

-- Emit exactly n low binary digits, as C's remainder buffer already contains.
def emitBits (u : Nat) : Nat → List Bool
  | 0 => []
  | n+1 => decide (u%2=1) :: emitBits (u/2) n
theorem emit_len (u n : Nat) : (emitBits u n).length = n := by
  induction n generalizing u with
  | zero => rfl
  | succ n ih => simp [emitBits,ih]
theorem emit_val (u n : Nat) (hu : u < 2^n) : value (emitBits u n) = u := by
  induction n generalizing u with
  | zero => simp at hu; simp [emitBits,value]; omega
  | succ n ih =>
    simp only [emitBits,value]
    have h : u/2 < 2^n := by rw [Nat.pow_succ] at hu; omega
    rw [ih _ h]
    by_cases h1 : u%2=1 <;> simp [bit,h1] <;> omega

-- One restoring quotient digit. Intermediate z<2d, so estimate is exactly 0 or 1;
-- if 1 would be too high, choose 0. No guessed multi-bit limb occurs.
def step (s d : Nat) (b : Bool) : Bool × Nat :=
  let z := 2*s+bit b
  if d ≤ z then (true,z-d) else (false,z)
theorem step_equation (s d : Nat) (b : Bool) (hs : s < d) :
    2*s+bit b = d * bit (step s d b).1 + (step s d b).2 ∧
    (step s d b).2 < d := by
  have hb := bit_lt b
  by_cases h : d ≤ 2*s+bit b
  · simp only [step,h,if_true,Prod.fst,Prod.snd,show bit true=1 by rfl,Nat.mul_one]; omega
  · simp only [step,h,if_false,Prod.fst,Prod.snd,show bit false=0 by rfl,Nat.mul_zero,Nat.zero_add]; exact ⟨True.intro, Nat.lt_of_not_ge h⟩
theorem step_buffer (s d bwidth : Nat) (b : Bool) (hs : s < d) (hd : d < 2^bwidth) :
    2*s+bit b < 2^(bwidth+1) := by
  rw [Nat.pow_succ]; have hb := bit_lt b; omega

-- Reverse recursion processes the high bit of low-part first, as pass does.
def restore (d s : Nat) : List Bool → List Bool × Nat
  | [] => ([],s)
  | b::bs =>
    let qr := restore d s bs
    let t := step qr.2 d b
    (t.1 :: qr.1,t.2)
theorem restore_len (d s : Nat) (xs : List Bool) :
    (restore d s xs).1.length = xs.length := by
  induction xs with
  | nil => rfl
  | cons b bs ih => simp [restore,ih]
theorem restore_inv (d s : Nat) (xs : List Bool) (hs : s<d) :
    s*2^xs.length + value xs = d * value (restore d s xs).1 + (restore d s xs).2
    ∧ (restore d s xs).2 < d := by
  induction xs with
  | nil => simp [restore,value,hs]
  | cons b bs ih =>
    have h := step_equation (restore d s bs).2 d b ih.2
    constructor
    · simp only [restore,List.length_cons,Nat.pow_succ,value,Nat.mul_add,Nat.mul_assoc]
      have hi := congrArg (fun t : Nat => 2*t) ih.1
      simp only [Nat.mul_add,Nat.mul_assoc] at hi
      rw [show s * (2^bs.length * 2) = 2 * (s*2^bs.length) by ac_rfl]
      rw [show d * (2 * value (restore d s bs).1) = 2*(d*value (restore d s bs).1) by ac_rfl]
      omega
    · exact h.2

def lowCount (a b : Nat) := a-b+1
def divPass (x y : List Bool) : List Bool × Nat :=
  let K := lowCount x.length y.length
  restore (value y) (value (x.drop K)) (x.take K)

theorem long_width (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length ≤ x.length) :
    lowCount x.length y.length ≤ x.length ∧
    value (x.drop (lowCount x.length y.length)) < value y := by
  have hb := canonical_minwidth hy
  have hK : lowCount x.length y.length ≤ x.length := by unfold lowCount; omega
  refine ⟨hK,?_⟩
  have hh := value_lt (x.drop (lowCount x.length y.length))
  rw [List.length_drop,show x.length-lowCount x.length y.length=y.length-1 by unfold lowCount; omega] at hh
  exact Nat.lt_of_lt_of_le hh (canonical_positive_lower hy hd)

theorem divPass_eq (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length ≤ x.length) :
    value x = value y * value (divPass x y).1 + (divPass x y).2
    ∧ (divPass x y).2 < value y := by
  have h := restore_inv (value y) (value (x.drop (lowCount x.length y.length)))
      (x.take (lowCount x.length y.length)) (long_width x y hy hd hab).2
  have hh := value_append (x.take (lowCount x.length y.length)) (x.drop (lowCount x.length y.length))
  rw [List.take_append_drop] at hh
  unfold divPass
  constructor
  · rw [hh,Nat.add_comm,Nat.mul_comm (2^(x.take (lowCount x.length y.length)).length)]
    exact h.1
  · exact h.2

def divmod (x y : List Bool) : List Bool × List Bool :=
  if value y = 0 || x.length < y.length then ([false],x)
  else
    let qr := divPass x y
    (canon qr.1,canon (emitBits qr.2 y.length))
theorem short_correct (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : x.length<y.length) :
    value x < value y := by
  have hx := value_lt x
  have hpow : 2^x.length ≤ 2^(y.length-1) := by
    apply Nat.pow_le_pow_of_le_right (by decide); omega
  exact Nat.lt_of_lt_of_le hx (Nat.le_trans hpow (canonical_positive_lower hy hd))

theorem euclidean (x y : List Bool) (hy : Canonical y) (hd : 0<value y) :
    value x = value y * value (divmod x y).1 + value (divmod x y).2
    ∧ value (divmod x y).2 < value y := by
  unfold divmod
  by_cases hab : x.length < y.length
  · simp [show value y ≠ 0 by omega,hab,value,bit,short_correct x y hy hd hab]
  · simp only [show value y ≠ 0 by omega,hab,decide_False,Bool.false_or,if_false]
    have hh := divPass_eq x y hy hd (by omega)
    have hr := Nat.lt_trans hh.2 (value_lt y)
    rw [canon_value,canon_value,emit_val _ _ hr]
    exact hh

theorem div_zero (x y : List Bool) (hy : value y = 0) : divmod x y = ([false],x) := by
  simp [divmod,hy]
theorem take_len (xs : List Bool) (n : Nat) : (xs.take n).length = min n xs.length := by
  induction xs generalizing n with
  | nil => cases n <;> simp [List.take]
  | cons b bs ih =>
    cases n with
    | zero => rfl
    | succ n => simp [List.take,ih]; omega

theorem division_room (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    Canonical (divmod x y).1 ∧ Canonical (divmod x y).2
    ∧ (divmod x y).1.length ≤ max 1 (x.length-y.length+1)
    ∧ (divmod x y).2.length ≤ max 1 (if value y=0 then x.length else min x.length y.length) := by
  unfold divmod
  by_cases hz : value y=0
  · simp [hz,Canonical]
    exact ⟨hx,by omega,by omega⟩
  by_cases hab : x.length < y.length
  · simp [hz,hab,Canonical,Nat.min_eq_left (by omega : x.length≤y.length)]
    exact ⟨hx,by omega,by omega⟩
  · simp only [hz,hab,decide_False,Bool.false_or,if_false]
    have hq := canon_length (divPass x y).1
    unfold divPass at hq
    rw [restore_len,take_len,Nat.min_eq_left (long_width x y hy (by omega) (by omega)).1] at hq
    have hr := canon_length (emitBits (divPass x y).2 y.length)
    rw [emit_len] at hr
    exact ⟨canon_normal _,canon_normal _,hq,by simpa [Nat.min_eq_right (by omega : y.length ≤ x.length)] using hr⟩

-- Count the action budget of one pass as B loads, K rounds, b final positions.
def roundsCount (B : Nat) : List Bool → Nat
  | [] => 0
  | _::bs => (3*B+1)+roundsCount B bs
theorem rounds_count (B : Nat) (xs : List Bool) : roundsCount B xs = xs.length*(3*B+1) := by
  induction xs with
  | nil => simp [roundsCount]
  | cons b bs ih => simp [roundsCount,ih,Nat.add_mul]; omega
def divCount (a b : Nat) (xs : List Bool) := 2*(b+1+roundsCount (b+1) (xs.take (a-b+1))+b)+3
theorem div_count (a b : Nat) (xs : List Bool) (ha : a=xs.length) (hb : 1≤b) (hab : b≤a) :
    divCount a b xs = 2*(b+1)+2*(a-b+1)*(3*(b+1)+1)+2*b+3 := by
  unfold divCount
  rw [rounds_count,take_len,Nat.min_eq_left (by omega : a-b+1 ≤ xs.length)]
  rw [Nat.mul_add, Nat.mul_add, Nat.mul_assoc]
end Digit
#print axioms Digit.canonical_inj
#print axioms Digit.euclidean
#print axioms Digit.div_zero
#print axioms Digit.division_room
#print axioms Digit.restore_inv
#print axioms Digit.step_buffer
#print axioms Digit.div_count
