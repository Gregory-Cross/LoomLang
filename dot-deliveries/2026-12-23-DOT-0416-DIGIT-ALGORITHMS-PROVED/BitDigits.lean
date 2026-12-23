import Lean
import Init.Data.Nat.Bitwise.Lemmas
namespace Digit
def bit (b : Bool) : Nat := if b then 1 else 0
def value : List Bool → Nat
  | [] => 0
  | b :: bs => bit b + 2 * value bs

def strip : List Bool → List Bool
  | [] => []
  | b :: bs =>
    match strip bs with
    | [] => if b then [true] else []
    | c :: cs => b :: c :: cs
def canon (xs : List Bool) : List Bool :=
  match strip xs with
  | [] => [false]
  | b :: bs => b :: bs

-- Normal zero-free lists end with a true digit.
inductive Normal : List Bool → Prop
  | nil : Normal []
  | last : Normal [true]
  | cons (b : Bool) (c : Bool) (cs : List Bool) :
      Normal (c :: cs) → Normal (b :: c :: cs)
def Canonical (xs : List Bool) : Prop :=
  xs = [false] ∨ (xs ≠ [] ∧ Normal xs)

theorem bit_lt (b : Bool) : bit b < 2 := by cases b <;> decide
theorem value_lt (xs : List Bool) : value xs < 2 ^ xs.length := by
  induction xs with
  | nil => decide
  | cons b bs ih =>
    simp only [value,List.length_cons,Nat.pow_succ]
    have := bit_lt b
    omega
theorem strip_value (xs : List Bool) : value (strip xs) = value xs := by
  induction xs with
  | nil => rfl
  | cons b bs ih =>
    simp only [strip,value]
    generalize h : strip bs = ys at ih ⊢
    cases ys with
    | nil => cases b <;> simp [value,bit] at ih ⊢ <;> omega
    | cons c cs => simp [value] at ih ⊢; omega
theorem strip_length (xs : List Bool) : (strip xs).length ≤ xs.length := by
  induction xs with
  | nil => decide
  | cons b bs ih =>
    simp only [strip,List.length_cons]
    generalize h : strip bs = ys at ih ⊢
    cases ys with
    | nil => cases b <;> simp
    | cons c cs => simp at ih ⊢; omega
theorem strip_normal (xs : List Bool) : Normal (strip xs) := by
  induction xs with
  | nil => exact Normal.nil
  | cons b bs ih =>
    simp only [strip]
    generalize h : strip bs = ys at ih ⊢
    cases ys with
    | nil => cases b; exact Normal.nil; exact Normal.last
    | cons c cs => exact Normal.cons b c cs ih
theorem canon_value (xs : List Bool) : value (canon xs) = value xs := by
  have h := strip_value xs
  simp only [canon]
  generalize he : strip xs = ys at h ⊢
  cases ys <;> simp [value,bit] at h ⊢ <;> omega
theorem canon_normal (xs : List Bool) : Canonical (canon xs) := by
  have hn := strip_normal xs
  simp only [canon,Canonical]
  generalize he : strip xs = ys at hn ⊢
  cases ys
  · exact Or.inl rfl
  · exact Or.inr ⟨by simp,hn⟩
theorem canon_length (xs : List Bool) : (canon xs).length ≤ max 1 xs.length := by
  have h := strip_length xs
  simp only [canon]
  generalize he : strip xs = ys at h ⊢
  cases ys <;> simp at h ⊢ <;> omega

def read : List Bool → Nat → Bool
  | [], _ => false
  | b :: _, 0 => b
  | _ :: bs, i+1 => read bs i
theorem read_bit (xs : List Bool) (i : Nat) : read xs i = (value xs).testBit i := by
  induction xs generalizing i with
  | nil => simp [read,value]
  | cons b bs ih =>
    cases i with
    | zero => cases b <;> simp [read,value,bit,Nat.add_mod]
    | succ i =>
      simp only [read,value,Nat.testBit_succ]
      rw [ih]
      congr 1
      have h := bit_lt b
      omega
theorem read_far (xs : List Bool) (i : Nat) (h : xs.length ≤ i) : read xs i = false := by
  induction xs generalizing i with
  | nil => rfl
  | cons b bs ih =>
    cases i with
    | zero => simp at h
    | succ i => apply ih; simp at h; omega

-- Each iteration emits one low-to-high column, padded by read.
def scan (f : Nat → Bool) : Nat → List Bool
  | 0 => []
  | n+1 => f 0 :: scan (fun i => f (i+1)) n
theorem scan_len (f : Nat → Bool) (n : Nat) : (scan f n).length = n := by
  induction n generalizing f with
  | zero => rfl
  | succ n ih => simp [scan,ih]
theorem read_scan (f : Nat → Bool) (n i : Nat) (h : i < n) : read (scan f n) i = f i := by
  induction n generalizing f i with
  | zero => omega
  | succ n ih =>
    cases i with
    | zero => rfl
    | succ i => simp only [scan,read]; apply ih; omega

def boolean (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool) : List Bool :=
  canon (scan (fun i => f (read x i) (read y i)) R)
-- The independent truth-table condition also covers bits beyond R.
theorem boolean_bits (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool)
    (h : ∀ i, R ≤ i → f (read x i) (read y i) = false) :
    ∀ i, (value (boolean f R x y)).testBit i = f (read x i) (read y i) := by
  intro i
  rw [boolean,canon_value,←read_bit]
  by_cases hi : i < R
  · exact read_scan _ _ _ hi
  · rw [read_far, h i (by omega)]
    rw [scan_len]; omega
def band (x y : List Bool) := boolean (· && ·) (min x.length y.length) x y
def bor (x y : List Bool) := boolean (· || ·) (max x.length y.length) x y
def bxor (x y : List Bool) := boolean Bool.xor (max x.length y.length) x y
theorem band_correct (x y : List Bool) : value (band x y) = value x &&& value y := by
  apply Nat.eq_of_testBit_eq; intro i
  rw [Nat.testBit_and,←read_bit x i,←read_bit y i]
  unfold band
  apply boolean_bits
  intro j hj
  by_cases h : x.length ≤ y.length
  · rw [Nat.min_eq_left h] at hj
    rw [read_far x j hj]; rfl
  · rw [Nat.min_eq_right (by omega)] at hj
    rw [read_far y j hj]; cases read x j <;> rfl
theorem bor_correct (x y : List Bool) : value (bor x y) = value x ||| value y := by
  apply Nat.eq_of_testBit_eq; intro i
  rw [Nat.testBit_or,←read_bit x i,←read_bit y i]
  unfold bor
  apply boolean_bits
  intro j hj
  rw [read_far x j (by omega),read_far y j (by omega)]; rfl
theorem bxor_correct (x y : List Bool) : value (bxor x y) = value x ^^^ value y := by
  apply Nat.eq_of_testBit_eq; intro i
  rw [Nat.testBit_xor,←read_bit x i,←read_bit y i]
  unfold bxor
  apply boolean_bits
  intro j hj
  rw [read_far x j (by omega),read_far y j (by omega)]; rfl
theorem boolean_room (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool) :
    Canonical (boolean f R x y) ∧ (boolean f R x y).length ≤ max 1 R := by
  constructor
  · exact canon_normal _
  · unfold boolean
    have h := canon_length (scan (fun i => f (read x i) (read y i)) R)
    rw [scan_len] at h; exact h
-- Descending scan through first 1 (or position 0) and exact emit.
def booleanCount (R c : Nat) := R-c+1+c
theorem boolean_count (R c : Nat) (h : c ≤ R) : booleanCount R c = R+1 := by
  unfold booleanCount; omega

def shl (x : List Bool) (y : List Bool) := canon (List.replicate (value y) false ++ x)
def shr (x : List Bool) (y : List Bool) := canon (x.drop (value y))
theorem value_append (xs ys : List Bool) :
    value (xs ++ ys) = value xs + 2^xs.length * value ys := by
  induction xs with
  | nil => simp [value]
  | cons x xs ih =>
    simp only [List.cons_append,value,List.length_cons,Nat.pow_succ,ih]
    rw [show value (List.append xs ys) = value xs + 2^xs.length * value ys from ih, Nat.mul_add]
    ac_rfl
theorem zeros_value (n : Nat) : value (List.replicate n false) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate,value,bit,ih]
theorem shl_correct (x y : List Bool) : value (shl x y) = value x <<< value y := by
  simp [shl,canon_value,value_append,zeros_value,Nat.shiftLeft_eq,Nat.mul_comm]
theorem drop_test (xs : List Bool) (n i : Nat) :
    read (xs.drop n) i = read xs (n+i) := by
  induction xs generalizing n i with
  | nil => cases n <;> rfl
  | cons b bs ih =>
    cases n with
    | zero => simp [read,List.drop]
    | succ n => simp [List.drop,read,ih,Nat.succ_add]
theorem shr_correct (x y : List Bool) : value (shr x y) = value x >>> value y := by
  apply Nat.eq_of_testBit_eq; intro i
  rw [shr,canon_value,Nat.testBit_shiftRight,←read_bit,←read_bit,drop_test]
theorem shl_room (x y : List Bool) :
    Canonical (shl x y) ∧ (shl x y).length ≤ max 1 (x.length + value y) := by
  constructor
  · exact canon_normal _
  · have h := canon_length (List.replicate (value y) false ++ x)
    simpa [shl,List.length_append,Nat.add_comm] using h
theorem shr_room (x y : List Bool) :
    Canonical (shr x y) ∧ (shr x y).length ≤ max 1 (x.length - value y) := by
  constructor
  · exact canon_normal _
  · have h := canon_length (x.drop (value y))
    simpa [shr,List.length_drop] using h
end Digit
#print axioms Digit.band_correct
#print axioms Digit.bor_correct
#print axioms Digit.bxor_correct
#print axioms Digit.shl_correct
#print axioms Digit.shr_correct
