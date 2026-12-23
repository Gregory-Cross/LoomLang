import BitDigits
namespace Digit
def coValue : List Nat → Nat
  | [] => 0
  | a :: as => a + 2 * coValue as
def coeff (xs : List Bool) := xs.map bit
theorem coeff_value (xs : List Bool) : coValue (coeff xs) = value xs := by
  induction xs with
  | nil => rfl
  | cons a as ih => simp [coeff,coValue,value] at ih ⊢; rw [ih]
-- Add coefficients into the existing scratch row. Assumption length xs ≤ ys.
def addRow : List Nat → List Nat → List Nat
  | [], ys => ys
  | _ :: _, [] => []
  | x::xs, y::ys => (x+y) :: addRow xs ys
theorem addRow_len (xs ys : List Nat) : (addRow xs ys).length = ys.length := by
  induction xs generalizing ys with
  | nil => rfl
  | cons x xs ih => cases ys <;> simp [addRow,ih]
theorem addRow_val (xs ys : List Nat) (h : xs.length ≤ ys.length) :
    coValue (addRow xs ys) = coValue xs + coValue ys := by
  induction xs generalizing ys with
  | nil => simp [addRow,coValue]
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      simp [addRow,coValue,ih ys (by simpa using h),Nat.mul_add]
      omega
theorem scale_val (s : Nat) (xs : List Nat) :
    coValue (xs.map (s*·)) = s * coValue xs := by
  induction xs with
  | nil => simp [coValue]
  | cons x xs ih => simp [coValue,ih,Nat.mul_add]; ac_rfl
theorem zeros_coValue (n : Nat) : coValue (List.replicate n 0) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate,coValue,ih]
-- Polynomial coefficient rows, padded to a+b (trailing empty column).
def columns : List Nat → List Nat → List Nat
  | [], ys => List.replicate ys.length 0
  | x::xs, ys => addRow (ys.map (x*·)) (0 :: columns xs ys)
theorem columns_len (xs ys : List Nat) : (columns xs ys).length = xs.length + ys.length := by
  induction xs with
  | nil => simp [columns]
  | cons x xs ih => simp [columns,addRow_len,ih]; omega
theorem columns_val (xs ys : List Nat) : coValue (columns xs ys) = coValue xs * coValue ys := by
  induction xs with
  | nil => simp [columns,coValue,zeros_coValue]
  | cons x xs ih =>
    unfold columns
    rw [addRow_val]
    · simp only [scale_val,coValue,ih,Nat.zero_add,Nat.add_mul,Nat.mul_assoc]
    · simp [columns_len]; omega

-- Carry sweep, one output column per iteration; remaining carry explicit.
def carryPass : Nat → List Nat → List Bool × Nat
  | c, [] => ([],c)
  | c, x::xs =>
    let total := c+x
    let qr := carryPass (total/2) xs
    (decide (total%2=1) :: qr.1, qr.2)
theorem carry_len (c : Nat) (xs : List Nat) : (carryPass c xs).1.length = xs.length := by
  induction xs generalizing c with
  | nil => rfl
  | cons x xs ih => simp [carryPass,ih]
theorem low_digit (n : Nat) : bit (decide (n%2=1)) + 2*(n/2) = n := by
  by_cases h : n%2=1 <;> simp [bit,h] <;> omega
theorem carry_val (c : Nat) (xs : List Nat) :
    value (carryPass c xs).1 + 2^xs.length * (carryPass c xs).2 = c + coValue xs := by
  induction xs generalizing c with
  | nil => simp [carryPass,value,coValue]
  | cons x xs ih =>
    simp only [carryPass,value,coValue,List.length_cons,Nat.pow_succ]
    have h := ih ((c+x)/2)
    have hd := low_digit (c+x)
    rw [show 2^xs.length * 2 * (carryPass ((c+x)/2) xs).2
          = 2*(2^xs.length * (carryPass ((c+x)/2) xs).2) by ac_rfl]
    omega

def productRaw (xs ys : List Bool) := carryPass 0 (columns (coeff xs) (coeff ys))
def product (xs ys : List Bool) := canon (productRaw xs ys).1
theorem product_carry (xs ys : List Bool) : (productRaw xs ys).2 = 0 := by
  let cs := columns (coeff xs) (coeff ys)
  have h := carry_val 0 cs
  rw [columns_len, columns_val, coeff_value, coeff_value, Nat.zero_add] at h
  simp only [coeff,List.length_map] at h
  change value (productRaw xs ys).1 + 2^(xs.length+ys.length) * (productRaw xs ys).2 = value xs * value ys at h
  have hprod : value xs * value ys < 2^(xs.length+ys.length) := by
    rw [Nat.pow_add]
    have hx := value_lt xs
    have hy := value_lt ys
    exact Nat.mul_lt_mul_of_lt_of_lt hx hy
  by_cases hn : (productRaw xs ys).2 = 0
  · exact hn
  have hp : 2^(xs.length+ys.length) ≤ 2^(xs.length+ys.length) * (productRaw xs ys).2 := by
    exact Nat.le_mul_of_pos_right _ (Nat.pos_of_ne_zero hn)
  omega
theorem product_correct (xs ys : List Bool) : value (product xs ys) = value xs * value ys := by
  unfold product
  rw [canon_value]
  have h := carry_val 0 (columns (coeff xs) (coeff ys))
  rw [columns_val,coeff_value,coeff_value] at h
  change value (productRaw xs ys).1 + 2^(columns (coeff xs) (coeff ys)).length * (productRaw xs ys).2 = 0+value xs*value ys at h
  simpa [product_carry] using h
theorem product_room (xs ys : List Bool) :
    Canonical (product xs ys) ∧ (product xs ys).length ≤ max 1 (xs.length+ys.length) := by
  constructor
  · exact canon_normal _
  · have h := canon_length (productRaw xs ys).1
    unfold product productRaw at *
    rw [carry_len,columns_len] at h
    simpa [coeff] using h
-- The row recurrence visits each pair exactly once; C traverses same pairs by k.
def pairs : Nat → Nat → Nat
  | 0, _ => 0
  | a+1, b => b + pairs a b
theorem pairs_exact (a b : Nat) : pairs a b = a*b := by
  induction a with
  | zero => simp [pairs]
  | succ a ih => simp [pairs,ih,Nat.add_mul]; omega
def productCount (a b : Nat) := 2*(pairs a b + (a+b))
theorem product_count (a b : Nat) : productCount a b = 2*(a*b+(a+b)) := by
  simp [productCount,pairs_exact]
end Digit
#print axioms Digit.product_correct
#print axioms Digit.product_room
#print axioms Digit.product_count
