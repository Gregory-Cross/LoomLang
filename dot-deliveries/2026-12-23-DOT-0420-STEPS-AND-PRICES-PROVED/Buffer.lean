import Counts
namespace Digit

-- Both lists have the same fixed B slots; high disagreement wins.
def cmp : List Bool → List Bool → Ordering
  | x::xs,y::ys =>
    match cmp xs ys with
    | .eq => if x=y then .eq else if x then .gt else .lt
    | .gt => .gt
    | .lt => .lt
  | _,_ => .eq
theorem compare_fixed (xs ys : List Bool) (hl : xs.length=ys.length) :
    (cmp xs ys = .lt ↔ value xs < value ys) ∧
    (cmp xs ys = .eq ↔ value xs = value ys) ∧
    (cmp xs ys = .gt ↔ value xs > value ys) := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => decide
    | cons y ys => simp at hl
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      simp only [List.length_cons] at hl
      have hh := ih ys (by omega)
      have hx := bit_lt x
      have hy := bit_lt y
      cases hc : cmp xs ys with
      | lt =>
        have h := hh.1.mp hc
        simp [cmp,hc,value]; omega
      | eq =>
        have h := hh.2.1.mp hc
        cases x <;> cases y <;> simp [cmp,hc,value,bit] <;> omega
      | gt =>
        have h := hh.2.2.mp hc
        simp [cmp,hc,value]; omega
-- One digit of subtraction with incoming borrow.
def subDigit (x y borrow : Bool) : Bool × Bool :=
  let u := bit x
  let v := bit y+bit borrow
  (decide ((u+2-v)%2=1),decide (u<v))
theorem borrow_digit (x y borrow : Bool) :
    bit x + 2*bit (subDigit x y borrow).2 =
      bit y + bit borrow + bit (subDigit x y borrow).1 := by
  cases x <;> cases y <;> cases borrow <;> decide
def subtract : List Bool → List Bool → Bool → List Bool × Bool
  | x::xs,y::ys,b =>
    let d := subDigit x y b
    let r := subtract xs ys d.2
    (d.1::r.1,r.2)
  | _,_,b => ([],b)
theorem subtract_fixed (xs ys : List Bool) (b : Bool) (hl : xs.length=ys.length) :
    value xs + 2^xs.length * bit (subtract xs ys b).2 =
      value ys + bit b + value (subtract xs ys b).1 := by
  induction xs generalizing ys b with
  | nil =>
    cases ys with
    | nil => simp [subtract,value]
    | cons y ys => simp at hl
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      simp only [List.length_cons] at hl
      have h := ih ys (subDigit x y b).2 (by omega)
      have hd := borrow_digit x y b
      simp only [subtract,value,List.length_cons,Nat.pow_succ]
      rw [show 2^xs.length*2*bit (subtract xs ys (subDigit x y b).2).2 =
        2*(2^xs.length*bit (subtract xs ys (subDigit x y b).2).2) by ac_rfl]
      omega
theorem subtract_length (xs ys : List Bool) (b : Bool) (hl : xs.length=ys.length) :
    (subtract xs ys b).1.length = xs.length := by
  induction xs generalizing ys b with
  | nil => cases ys <;> simp [subtract] at *
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      simp only [List.length_cons] at hl
      simp [subtract,ih ys _ (by omega : xs.length=ys.length)]
theorem no_final_borrow (xs ys : List Bool) (hl : xs.length=ys.length)
    (hge : value ys≤value xs) :
    (subtract xs ys false).2=false ∧
    value (subtract xs ys false).1=value xs-value ys := by
  have h := subtract_fixed xs ys false hl
  have hlt := value_lt ((subtract xs ys false).1)
  rw [subtract_length xs ys false hl] at hlt
  cases hb : (subtract xs ys false).2 <;> simp [hb,bit] at h ⊢
  · omega
  · omega
-- Exact comparison/subtraction implements the restoring decision on B digits.
def bufferedStep (s d B : Nat) (b : Bool) : Bool × Nat :=
  let z := emitBits (2*s+bit b) B
  let ds := emitBits d B
  if cmp z ds = .lt then (false,value z)
  else (true,value (subtract z ds false).1)
theorem buffered_step (s d B : Nat) (b : Bool)
    (hz : 2*s+bit b<2^B) (hd : d<2^B) :
    bufferedStep s d B b = step s d b := by
  have hlen : (emitBits (2*s+bit b) B).length=(emitBits d B).length := by
    rw [emit_len,emit_len]
  have h := (compare_fixed _ _ hlen).1
  rw [emit_val _ _ hz,emit_val _ _ hd] at h
  unfold bufferedStep step
  by_cases hc : d ≤ 2*s+bit b
  · have hn : ¬cmp (emitBits (2*s+bit b) B) (emitBits d B) = .lt := by
      intro hh; have h' := h.mp hh; omega
    simp only [hn,hc,if_false,if_true]
    have hge : value (emitBits d B) ≤ value (emitBits (2*s+bit b) B) := by
      rw [emit_val _ _ hz,emit_val _ _ hd]; exact hc
    have hs := (no_final_borrow _ _ hlen hge).2
    rw [hs,emit_val _ _ hz,emit_val _ _ hd]
  · have hlt := h.mpr (by omega)
    simp [hc,hlt,emit_val _ _ hz]
end Digit
