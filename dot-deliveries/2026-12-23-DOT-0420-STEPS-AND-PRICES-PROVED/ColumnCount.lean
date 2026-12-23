import Product
namespace Digit
namespace ColumnCount

def atN : List Nat → Nat → Nat
  | [], _ => 0
  | x::_, 0 => x
  | _::xs, k+1 => atN xs k

theorem atN_far (xs : List Nat) (k : Nat) (h : xs.length ≤ k) :
    atN xs k = 0 := by
  induction xs generalizing k with
  | nil => rfl
  | cons x xs ih =>
    cases k with
    | zero => simp at h
    | succ k => apply ih; simp at h; omega

theorem atN_map (f : Nat → Nat) (hf : f 0 = 0) (xs : List Nat) (k : Nat) :
    atN (xs.map f) k = f (atN xs k) := by
  induction xs generalizing k with
  | nil => exact hf.symm
  | cons x xs ih => cases k <;> simp [atN,ih]

theorem atN_addRow (xs ys : List Nat) (h : xs.length ≤ ys.length) (k : Nat) :
    atN (addRow xs ys) k = atN xs k + atN ys k := by
  induction xs generalizing ys k with
  | nil => simp [atN,addRow]
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      cases k with
      | zero => rfl
      | succ k => exact ih ys (by simpa using h) k

-- Active pair sequence is i=0..min(k,a-1), skipping k-i≥b.
-- Skips perform no digit product. This enumerates exactly lo..hi in C.
def diagonal : List Nat → List Nat → Nat → Nat × Nat
  | [], _, _ => (0,0)
  | x::_, ys, 0 =>
      if 0 < ys.length then (x * atN ys 0,1) else (0,0)
  | x::xs, ys, k+1 =>
      let next := diagonal xs ys k
      if k+1 < ys.length then (x * atN ys (k+1) + next.1, next.2+1)
      else next

-- Accumulate the pair immediately (C inner loop order), then proceed.
def diagonalAcc : List Nat → List Nat → Nat → Nat → Nat → Nat × Nat
  | [], _, _, sum, steps => (sum,steps)
  | x::_, ys, 0, sum, steps =>
      if 0 < ys.length then (sum+x*atN ys 0,steps+1) else (sum,steps)
  | x::xs, ys, k+1, sum, steps =>
      if k+1 < ys.length then diagonalAcc xs ys k (sum+x*atN ys (k+1)) (steps+1)
      else diagonalAcc xs ys k sum steps

theorem diagonalAcc_correct (xs ys : List Nat) (k sum steps : Nat) :
    diagonalAcc xs ys k sum steps =
      (sum+(diagonal xs ys k).1, steps+(diagonal xs ys k).2) := by
  induction xs generalizing k sum steps with
  | nil => simp [diagonalAcc,diagonal]
  | cons x xs ih =>
    cases k with
    | zero => simp [diagonalAcc,diagonal]; split <;> simp
    | succ k =>
      simp only [diagonalAcc,diagonal]
      split
      · rw [ih]
        congr 1 <;> omega
      · exact ih k sum steps

theorem diagonal_val (xs ys : List Nat) (k : Nat) :
    (diagonal xs ys k).1 = atN (columns xs ys) k := by
  induction xs generalizing k with
  | nil =>
    simp [diagonal,columns]
    induction ys.length generalizing k with
    | zero => rfl
    | succ n ih => cases k <;> simp [List.replicate,atN] <;> apply ih
  | cons x xs ih =>
    unfold columns
    rw [atN_addRow _ _ (by simp [columns_len]; omega), atN_map _ (by simp)]
    cases k with
    | zero =>
      simp only [diagonal, atN, Nat.add_zero]
      split
      · rfl
      · have hz := atN_far ys 0 (by omega)
        rw [hz]; simp
    | succ k =>
      simp only [diagonal, atN]
      rw [← ih]
      split
      · rfl
      · have hz := atN_far ys (k+1) (by omega)
        rw [hz]; simp

def ones (xs : List Nat) : List Nat := xs.map (fun _ => 1)
theorem atN_ones (xs : List Nat) (k : Nat) (h : k < xs.length) :
    atN (ones xs) k = 1 := by
  induction xs generalizing k with
  | nil => simp at h; omega
  | cons x xs ih =>
    cases k with
    | zero => rfl
    | succ k => exact ih k (by simp at h; omega)

theorem diagonal_count (xs ys : List Nat) (k : Nat) :
    (diagonal xs ys k).2 = (diagonal (ones xs) (ones ys) k).1 := by
  induction xs generalizing k with
  | nil => rfl
  | cons x xs ih =>
    cases k with
    | zero =>
      simp only [ones,List.map_cons,diagonal,List.length_map]
      split
      · rw [show atN (List.map (fun _ => 1) ys) 0 = 1 from atN_ones ys 0 (by assumption)]
      · rfl
    | succ k =>
      simp only [ones,List.map_cons,diagonal,List.length_map]
      split
      · rw [show atN (List.map (fun _ => 1) ys) (k+1) = 1 from atN_ones ys (k+1) (by assumption)]
        simp only [Nat.mul_one]
        change (diagonal xs ys k).2 + 1 = 1 + (diagonal (ones xs) (ones ys) k).1
        rw [ih k]
        omega
      · exact ih k

def enum (f : Nat → Nat) : Nat → List Nat
  | 0 => []
  | n+1 => f 0 :: enum (fun i => f (i+1)) n
theorem enum_atN (xs : List Nat) : enum (atN xs) xs.length = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [enum,atN,ih]
theorem enum_congr (f g : Nat → Nat) (h : ∀ i, f i = g i) (n : Nat) :
    enum f n = enum g n := by
  have hh : f = g := funext h
  rw [hh]

def total : List Nat → Nat
  | [] => 0
  | x::xs => x + total xs
theorem total_addRow (xs ys : List Nat) (h : xs.length ≤ ys.length) :
    total (addRow xs ys) = total xs + total ys := by
  induction xs generalizing ys with
  | nil => simp [total,addRow]
  | cons x xs ih =>
    cases ys with
    | nil => simp at h
    | cons y ys =>
      simp [total,addRow,ih ys (by simpa using h)]; omega
theorem total_scale (xs : List Nat) (s : Nat) :
    total (xs.map (s*·)) = s * total xs := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => simp [total,ih,Nat.mul_add]
theorem total_zero (n : Nat) : total (List.replicate n 0) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate,total,ih]
theorem total_columns (xs ys : List Nat) :
    total (columns xs ys) = total xs * total ys := by
  induction xs with
  | nil => simp [columns,total,total_zero]
  | cons x xs ih =>
    unfold columns
    rw [total_addRow _ _ (by simp [columns_len]; omega),total_scale]
    simp [total,ih,Nat.add_mul]
theorem total_ones (xs : List Nat) : total (ones xs) = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [ones,total] at ih ⊢; omega

structure Run where
  digits : List Bool
  carry : Nat
  actions : Nat

-- The diagonal and parity/carry are computed before the next column.
def sweep (f : Nat → Nat × Nat) : Nat → Nat → Run
  | 0, c => ⟨[], c, 0⟩
  | n+1, c =>
    let d := f 0
    let z := c + d.1
    let rest := sweep (fun i => f (i+1)) n (z/2)
    ⟨decide (z%2=1) :: rest.digits, rest.carry, d.2+1+rest.actions⟩

theorem sweep_value (f : Nat → Nat × Nat) (n c : Nat) :
    ((sweep f n c).digits, (sweep f n c).carry) =
      carryPass c (enum (fun i => (f i).1) n) := by
  induction n generalizing f c with
  | zero => rfl
  | succ n ih =>
    simp only [sweep,enum,carryPass]
    have h := ih (fun i => f (i+1)) ((c+(f 0).1)/2)
    exact congrArg (fun p : List Bool × Nat => (decide ((c+(f 0).1)%2=1)::p.1,p.2)) h

theorem sweep_count (f : Nat → Nat × Nat) (n c : Nat) :
    (sweep f n c).actions = n + total (enum (fun i => (f i).2) n) := by
  induction n generalizing f c with
  | zero => rfl
  | succ n ih => simp [sweep,enum,total,ih]; omega

def pass (xs ys : List Nat) : Run :=
  sweep (fun k => diagonalAcc xs ys k 0 0) (xs.length+ys.length) 0

theorem pass_correct (xs ys : List Nat) :
    ((pass xs ys).digits, (pass xs ys).carry) = carryPass 0 (columns xs ys) := by
  unfold pass
  simp only [diagonalAcc_correct,Nat.zero_add]
  rw [sweep_value, enum_congr _ (atN (columns xs ys)) (diagonal_val xs ys)]
  rw [← columns_len,enum_atN]

theorem pass_count (xs ys : List Nat) :
    (pass xs ys).actions = xs.length+ys.length + xs.length*ys.length := by
  unfold pass
  simp only [diagonalAcc_correct,Nat.zero_add]
  rw [sweep_count, enum_congr _ (atN (columns (ones xs) (ones ys))) (fun k => (diagonal_count xs ys k).trans (diagonal_val _ _ k))]
  have h : (columns (ones xs) (ones ys)).length = xs.length+ys.length := by simp [columns_len,ones]
  rw [← h,enum_atN,total_columns,total_ones,total_ones,h]

def twoPass (xs ys : List Bool) : List Bool × Nat :=
  let size := pass (coeff xs) (coeff ys)
  let emit := pass (coeff xs) (coeff ys)
  (canon emit.digits, size.actions+emit.actions)

def price (a b : Nat) := 2*(a*b+(a+b))

theorem twoPass_correct (xs ys : List Bool) : (twoPass xs ys).1 = product xs ys := by
  have h := congrArg Prod.fst (pass_correct (coeff xs) (coeff ys))
  simpa [twoPass,product,productRaw] using congrArg canon h
theorem twoPass_price (xs ys : List Bool) :
    (twoPass xs ys).2 = price xs.length ys.length := by
  simp [twoPass,pass_count,price,coeff]
  omega
theorem output_room (xs ys : List Bool) :
    (twoPass xs ys).1.length ≤ max 1 (xs.length+ys.length) := by
  rw [twoPass_correct]
  exact (product_room xs ys).2

end ColumnCount
end Digit
#print axioms Digit.ColumnCount.twoPass_correct
#print axioms Digit.ColumnCount.twoPass_price
#print axioms Digit.ColumnCount.output_room

namespace Digit.ColumnCount
-- A separate forward sizing pass, with no list of emitted digits stored.
structure Sized where
  width : Nat
  carry : Nat
  actions : Nat

def sizeSweep (f : Nat → Nat × Nat) : Nat → Nat → Nat → Nat → Sized
  | 0, _, w, c => ⟨w,c,0⟩
  | n+1, k, w, c =>
    let d := f 0
    let z := c+d.1
    let w' := if z%2=1 then k+1 else w
    let rest := sizeSweep (fun i => f (i+1)) n (k+1) w' (z/2)
    ⟨rest.width,rest.carry,d.2+1+rest.actions⟩

def widthScan : List Bool → Nat → Nat → Nat
  | [], _, w => w
  | b::bs, k, w => widthScan bs (k+1) (if b then k+1 else w)

theorem sizeSweep_shape (f : Nat → Nat × Nat) (n k w c : Nat) :
    sizeSweep f n k w c = ⟨widthScan (sweep f n c).digits k w,(sweep f n c).carry,(sweep f n c).actions⟩ := by
  induction n generalizing f k w c with
  | zero => rfl
  | succ n ih =>
    simp only [sizeSweep,sweep,widthScan]
    rw [ih]
    simp

-- With k already scanned, each subsequent write can increase width at most by 1.
theorem widthScan_bound (bs : List Bool) (k w : Nat) :
    widthScan bs k w ≤ max w (k+bs.length) := by
  induction bs generalizing k w with
  | nil => simp [widthScan,Nat.le_max_left]
  | cons b bs ih =>
    have h := ih (k+1) (if b then k+1 else w)
    cases b <;> simp [widthScan] at h ⊢ <;> omega

theorem widthScan_positive (bs : List Bool) (k w : Nat) (h : 1 ≤ w) :
    1 ≤ widthScan bs k w := by
  induction bs generalizing k w with
  | nil => exact h
  | cons b bs ih => apply ih; cases b <;> simp <;> omega

theorem sweep_len (f : Nat → Nat × Nat) (n c : Nat) : (sweep f n c).digits.length = n := by
  induction n generalizing f c with
  | zero => rfl
  | succ n ih => simp [sweep,ih]

theorem size_room (f : Nat → Nat × Nat) (n : Nat) :
    1 ≤ (sizeSweep f n 0 1 0).width ∧
      (sizeSweep f n 0 1 0).width ≤ max 1 n := by
  rw [sizeSweep_shape]
  constructor
  · exact widthScan_positive _ _ _ (by decide)
  · have h := widthScan_bound (sweep f n 0).digits 0 1
    simpa [sweep_len] using h

-- Emission pass computes every column, but saves only the allocated prefix.
def emitSweep (f : Nat → Nat × Nat) : Nat → Nat → Nat → Run
  | 0, _, c => ⟨[],c,0⟩
  | n+1, room, c =>
    let d := f 0
    let z := c+d.1
    let rest := emitSweep (fun i => f (i+1)) n (room-1) (z/2)
    ⟨if room=0 then [] else decide (z%2=1)::rest.digits,rest.carry,d.2+1+rest.actions⟩

theorem emitSweep_shape (f : Nat → Nat × Nat) (n room c : Nat) :
    emitSweep f n room c =
      ⟨(sweep f n c).digits.take room,(sweep f n c).carry,(sweep f n c).actions⟩ := by
  induction n generalizing f room c with
  | zero => cases room <;> rfl
  | succ n ih =>
    simp only [emitSweep,sweep]
    rw [ih]
    cases room <;> simp

theorem take_room (xs : List Bool) (room : Nat) : (xs.take room).length ≤ room := by
  induction xs generalizing room with
  | nil => cases room <;> simp
  | cons x xs ih => cases room with
    | zero => simp
    | succ room => simp; have h := ih room; omega

theorem emit_room (f : Nat → Nat × Nat) (n room c : Nat) :
    (emitSweep f n room c).digits.length ≤ room := by
  rw [emitSweep_shape]
  exact take_room _ _
end Digit.ColumnCount
#print axioms Digit.ColumnCount.sizeSweep_shape
#print axioms Digit.ColumnCount.emitSweep_shape
#print axioms Digit.ColumnCount.size_room
#print axioms Digit.ColumnCount.emit_room
namespace Digit.ColumnCount
theorem widthScan_exact (bs : List Bool) (k w : Nat) :
    widthScan bs k w =
      match strip bs with
      | [] => w
      | b::rest => k+(b::rest).length := by
  induction bs generalizing k w with
  | nil => rfl
  | cons b bs ih =>
    simp only [widthScan,strip]
    rw [ih]
    cases h : strip bs with
    | nil => cases b <;> simp
    | cons c cs => simp [Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]

theorem take_strip (xs : List Bool) : xs.take (strip xs).length = strip xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [strip]
    cases h : strip xs with
    | nil => cases x <;> simp [List.take]
    | cons y ys =>
      simp [List.take] at ih ⊢
      simpa [h] using ih

theorem zero_strip_head (x : Bool) (xs : List Bool) (h : strip (x::xs) = []) : x = false := by
  cases x <;> simp [strip] at h ⊢
  split at h <;> contradiction

theorem exact_emit (xs : List Bool) (h : xs ≠ []) :
    xs.take (widthScan xs 0 1) = canon xs := by
  rw [widthScan_exact]
  have ht := take_strip xs
  cases hs : strip xs with
  | nil =>
    cases xs with
    | nil => contradiction
    | cons x xs =>
      have hx := zero_strip_head x xs hs
      subst x
      simp [canon,hs,List.take]
  | cons x xs => simpa [canon,hs,Nat.zero_add] using ht

def cTwoPass (xs ys : List Bool) : List Bool × Nat :=
  let a := xs.length
  let b := ys.length
  let f := fun k => diagonalAcc (coeff xs) (coeff ys) k 0 0
  let first := sizeSweep f (a+b) 0 1 0
  let second := emitSweep f (a+b) first.width 0
  (second.digits,first.actions+second.actions)

theorem cTwoPass_eq (xs ys : List Bool) (h : 0 < xs.length+ys.length) :
    cTwoPass xs ys = twoPass xs ys := by
  unfold cTwoPass twoPass pass
  simp only [coeff,List.length_map,sizeSweep_shape,emitSweep_shape]
  rw [exact_emit _ (by intro he; have hl := sweep_len (fun k => diagonalAcc (coeff xs) (coeff ys) k 0 0) (xs.length+ys.length) 0; change (sweep (fun k => diagonalAcc (coeff xs) (coeff ys) k 0 0) (xs.length+ys.length) 0).digits = [] at he; rw [he] at hl; simp at hl; omega)]

theorem cTwoPass_correct (xs ys : List Bool) (h : 0 < xs.length+ys.length) :
    (cTwoPass xs ys).1 = product xs ys := by
  rw [cTwoPass_eq xs ys h,twoPass_correct]
theorem cTwoPass_price (xs ys : List Bool) (h : 0 < xs.length+ys.length) :
    (cTwoPass xs ys).2 = price xs.length ys.length := by
  rw [cTwoPass_eq xs ys h,twoPass_price]
end Digit.ColumnCount
#print axioms Digit.ColumnCount.cTwoPass_correct
#print axioms Digit.ColumnCount.cTwoPass_price

namespace Digit.ColumnCount
theorem diagonal_steps_bound (xs ys : List Nat) (k : Nat) :
    (diagonal xs ys k).2 ≤ xs.length ∧
    (diagonal xs ys k).2 ≤ ys.length ∧
    (diagonal xs ys k).2 ≤ k+1 := by
  induction xs generalizing k with
  | nil => simp [diagonal]
  | cons x xs ih =>
    cases k with
    | zero =>
      simp only [diagonal]
      split <;> simp <;> omega
    | succ k =>
      have hh := ih k
      simp only [diagonal]
      split <;> simp <;> omega

theorem atN_coeff_le (xs : List Bool) (k : Nat) : atN (coeff xs) k ≤ 1 := by
  induction xs generalizing k with
  | nil => simp [coeff,atN]
  | cons x xs ih =>
    cases k with
    | zero => change bit x ≤ 1; cases x <;> decide
    | succ k => exact ih k

theorem diagonal_coeff_bound (xs ys : List Bool) (k : Nat) :
    (diagonal (coeff xs) (coeff ys) k).1 ≤ (diagonal (coeff xs) (coeff ys) k).2 := by
  induction xs generalizing k with
  | nil => simp [coeff,diagonal]
  | cons x xs ih =>
    cases k with
    | zero =>
      simp only [coeff,List.map_cons,diagonal]
      split
      · have h := atN_coeff_le ys 0
        change bit x * atN (coeff ys) 0 ≤ 1
        cases x <;> simp [bit] <;> omega
      · decide
    | succ k =>
      simp only [coeff,List.map_cons,diagonal]
      split
      · have h := atN_coeff_le ys (k+1)
        have h2 := ih k
        change bit x * atN (coeff ys) (k+1) + (diagonal (coeff xs) (coeff ys) k).1 ≤ (diagonal (coeff xs) (coeff ys) k).2 + 1
        cases x <;> simp [bit] <;> omega
      · exact ih k

theorem column_bound (xs ys : List Bool) (k : Nat) :
    (diagonalAcc (coeff xs) (coeff ys) k 0 0).1 ≤ min xs.length ys.length := by
  rw [diagonalAcc_correct]
  simp only [Nat.zero_add]
  have h := diagonal_coeff_bound xs ys k
  have h2 := diagonal_steps_bound (coeff xs) (coeff ys) k
  simp only [coeff,List.length_map] at h2; change (diagonal (coeff xs) (coeff ys) k).2 ≤ xs.length ∧ (diagonal (coeff xs) (coeff ys) k).2 ≤ ys.length ∧ (diagonal (coeff xs) (coeff ys) k).2 ≤ k+1 at h2
  omega

theorem carry_step_bound (xs ys : List Bool) (k c : Nat)
    (h : c ≤ min xs.length ys.length) :
    c+(diagonalAcc (coeff xs) (coeff ys) k 0 0).1 ≤ 2*min xs.length ys.length ∧
    (c+(diagonalAcc (coeff xs) (coeff ys) k 0 0).1)/2 ≤ min xs.length ys.length := by
  have h2 := column_bound xs ys k
  omega

theorem sweep_carry_bound (f : Nat → Nat × Nat) (n c m : Nat)
    (h : c ≤ m) (hf : ∀ k, (f k).1 ≤ m) :
    (sweep f n c).carry ≤ m := by
  induction n generalizing f c with
  | zero => exact h
  | succ n ih =>
    simp only [sweep]
    apply ih
    · have h2 := hf 0; omega
    · intro k; exact hf (k+1)

end Digit.ColumnCount
#print axioms Digit.ColumnCount.carry_step_bound
#print axioms Digit.ColumnCount.sweep_carry_bound
