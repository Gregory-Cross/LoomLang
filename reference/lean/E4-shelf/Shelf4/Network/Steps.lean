import Shelf4.Network.Program
import Shelf4.Network.Columns
import Shelf4.Network.Zeros
/-
What the definitions 2 to 9 of the program return.
-/
namespace LoomE4.Network

/-- What a case analysis of an order returns that has a branch a for "equal" and b for the rest. -/
def onOrder (w : Value) (a : Value → Option Value) (b : Option Value) : Option Value :=
  match w with
  | .case c j p => if c = ⟨"order", 3⟩ then if 1 = j then a p else b else some .none
  | _ => some .none

section
variable {call : Nat → List Value → Option Value} {env : List Value} {s : Site}
theorem ev_loc {i} : ev call env (.loc s i) = env[i]? := by rw [ev]
theorem ev_lit {v} : ev call env (.lit s v) = some v := by rw [ev]
theorem ev_let {a b} : ev call env (.letIn s a b) = (ev call env a).bind fun v => ev call (v :: env) b := by rw [ev]
theorem ev_call {f es} : ev call env (.call s f es) = (evs call env es).bind (call f) := by rw [ev]
theorem ev_tup {es} : ev call env (.tup s es) = (evs call env es).bind fun vs => some (.tuple vs) := by rw [ev]
theorem ev_cas {c j e} : ev call env (.cas s c j e) = (ev call env e).bind fun v => some (.case c j v) := by rw [ev]
theorem ev_prim {op l r} : ev call env (.prim s op l r) =
    (ev call env l).bind fun x => (ev call env r).bind fun y => some (primEvent op x y).2 := by rw [ev]

theorem ev_len {t} : ev call env (.len s t) = (ev call env t).bind fun v => some (lengthEvent v).2 := by rw [ev]
theorem ev_get {t i} : ev call env (.get s t i) =
    (ev call env t).bind fun x => (ev call env i).bind fun y => some (getEvent x y).2 := by rw [ev]

theorem ev_order {e a b} : ev call env (.caseOf s e ⟨"order", 3⟩ [(1, a)] (some b)) =
    (ev call env e).bind fun w => onOrder w (fun p => ev call (p :: env) a) (ev call env b) := by rw [ev]; rfl
end

/-- What definition 2 returns. -/
def ebit (a b : Value) : Nat := match a, b with | .nat a, .nat b => if a = b then 1 else 0 | _, _ => 0

/-- What definition 3 returns. -/
def lbit (a b : Value) : Nat := match a, b with | .nat a, .nat b => if a < b then 1 else 0 | _, _ => 0
theorem eq_sem (x y : Value) : program.value 2 [x, y] = some (.nat (ebit x y)) := by
  rw [val_eq, body_eq]
  simp only [ev_loc, ev_call, ev_prim, evs, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some,
    val_eqResult, rules_eqResult, firstMatch, fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h : a < b
  · simp [primEvent, orderOf, order, Value.empty, Pattern.fit, ev, ebit, h, Nat.ne_of_lt h]
  · by_cases he : a = b <;> simp [primEvent, orderOf, order, Value.empty, Pattern.fit, ev, ebit, h, he]

theorem lt_sem (x y : Value) : program.value 3 [x, y] = some (.nat (lbit x y)) := by
  rw [val_lt, body_lt]
  simp only [ev_loc, ev_call, ev_prim, evs, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some,
    val_ltResult, rules_ltResult, firstMatch, fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h : a < b
  · simp [primEvent, orderOf, order, Value.empty, Pattern.fit, ev, lbit, h]
  · by_cases he : a = b <;> simp [primEvent, orderOf, order, Value.empty, Pattern.fit, ev, lbit, h, he]

/-- The form of every branch in the program: a number is compared with 1. -/
theorem guard_nat (a : Nat) (yes no : Option Value) :
  onOrder (primEvent .compare (.nat a) (.nat 1)).2 (fun _ => yes) no = if a = 1 then yes else no := by
  by_cases h : a < 1
  · simp [primEvent, orderOf, order, onOrder, h, Nat.ne_of_lt h]
  · by_cases he : a = 1 <;> simp [primEvent, orderOf, order, onOrder, h, he]

theorem add_nat (a b : Nat) : (primEvent .add (.nat a) (.nat b)).2 = .nat (a+b) := rfl
theorem sub_nat (a b : Nat) : (primEvent .sub (.nat a) (.nat b)).2 = .nat (a-b) := rfl
theorem get_nat {vs i} : (getEvent (.tuple vs) (.nat i)).2 = (vs[i]?).getD .none := by
  simp only [getEvent]; cases vs[i]? <;> rfl

/-- A length is known only of a tuple. -/
theorem length_nat {w m} : (lengthEvent w).2 = .nat m ↔ ∃ vs, w = .tuple vs ∧ vs.length = m := by
  cases w <;> simp [lengthEvent, Value.none]

theorem shl_nat (a b : Nat) : (primEvent .shl (.nat a) (.nat b)).2 = .nat (a <<< b) := rfl
theorem shr_nat (a b : Nat) : (primEvent .shr (.nat a) (.nat b)).2 = .nat (a >>> b) := rfl
theorem bor_nat (a b : Nat) : (primEvent .bor (.nat a) (.nat b)).2 = .nat (a ||| b) := rfl
theorem band_nat (a b : Nat) : (primEvent .band (.nat a) (.nat b)).2 = .nat (a &&& b) := rfl
theorem bxor_nat (a b : Nat) : (primEvent .bxor (.nat a) (.nat b)).2 = .nat (a ^^^ b) := rfl
theorem one_shl (n : Nat) : 1 <<< n = 2^n := by rw [Nat.shiftLeft_eq]; simp

/-- The value of a call becomes what the body writes down, in numbers and calls; `ebit` and `lbit` stay. -/
macro "body_raw " value:ident text:ident : tactic => `(tactic|
  (rw [$value:ident, $text:ident]
   simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get, ev_order, evs, List.getElem?_cons_zero,
     List.getElem?_cons_succ, Option.bind_some, Option.bind_assoc, eq_sem, lt_sem, guard_nat, add_nat, sub_nat, shl_nat, shr_nat, bor_nat,
     band_nat, bxor_nat, one_shl]))

/-- The same with `ebit` and `lbit` written out. -/
macro "body " value:ident text:ident : tactic => `(tactic| (body_raw $value $text; try simp only [ebit, lbit]))

theorem repeat_sem (N span v : Nat) (hs : 0 < span) :
    program.value 4 [.nat v, .nat span, .nat N] = some (.nat (repeatMask N span v)) := by
  body val_repeat body_repeat
  rw [repeatMask]
  by_cases h : span < N
  · simp [h, hs]
    exact repeat_sem N (span+span) (v ||| (v <<< span)) (by omega)
  · simp [h]
termination_by N-span
decreasing_by omega

theorem column_sem (n i : Nat) :
    program.value 5 [.nat (2^i), .nat (2^n)] = some (.nat (makeColumn n i)) := by
  body val_column body_column
  exact repeat_sem _ _ _ (by have h := Nat.two_pow_pos i; omega)

/-- A list as pairs in pairs. -/
def linked : List Nat → Value
 | [] => .tuple []
 | x::xs => .tuple [.nat x, linked xs]

/-- The columns before the first comparator. -/
def starts (n : Nat) : List Nat := (List.range n).map (makeColumn n)

theorem linked_head (x : Nat) (xs : List Nat) : (getEvent (linked (x::xs)) (.nat 0)).2 = .nat x := rfl
theorem linked_tail (x : Nat) (xs : List Nat) : (getEvent (linked (x::xs)) (.nat 1)).2 = linked xs := rfl
theorem build_sem (N n : Nat) (xs : List Nat) :
    program.value 6 [.nat n, .nat (2^N), linked xs] =
      some (linked ((List.range n).map (makeColumn N) ++ xs)) := by
  induction n generalizing xs with
  | zero =>
    body val_build body_build
    simp
  | succ n ih =>
    body val_build body_build
    simp only [Nat.succ_ne_zero, ite_false, Nat.reduceEqDiff, Nat.add_sub_cancel]
    rw [column_sem N n]
    simp only [Option.bind_some]
    rw [show Value.tuple [.nat (makeColumn N n), linked xs] = linked (makeColumn N n::xs) by rfl, ih]
    simp [List.range_succ, List.map_append, List.append_assoc]

theorem at_sem (xs : List Nat) (i : Nat) (hi : i < xs.length) :
    program.value 7 [linked xs, .nat i] = some (.nat (read xs i)) := by
  induction xs generalizing i with
  | nil => simp at hi
  | cons x xs ih =>
    cases i with
    | zero => body val_at body_at; simp [linked_head, read]
    | succ i =>
      body val_at body_at
      simp only [Nat.succ_ne_zero, ite_false, Nat.reduceEqDiff, Nat.add_sub_cancel, linked_tail]
      exact ih i (by simpa using hi)

theorem put_sem (xs : List Nat) (i v : Nat) (hi : i < xs.length) :
    program.value 8 [linked xs, .nat i, .nat v] = some (linked (xs.set i v)) := by
  induction xs generalizing i with
  | nil => simp at hi
  | cons x xs ih =>
    cases i with
    | zero => body val_put body_put; simp only [ite_true, linked_tail]; rfl
    | succ i =>
      body val_put body_put
      simp only [Nat.succ_ne_zero, ite_false, Nat.reduceEqDiff, Nat.add_sub_cancel, linked_tail, linked_head]
      rw [ih i (by simpa using hi)]
      rfl

theorem step_sem (xs : List Nat) (i j : Nat) (hi : i < xs.length) (hj : j < xs.length) :
    program.value 9 [linked xs, .nat i, .nat j] =
      some (linked (stepPacked (i, j) xs)) := by
  body val_step body_step
  rw [at_sem xs i hi]
  simp only [Option.bind_some]
  rw [at_sem xs j hj]
  simp only [Option.bind_some, band_nat, bor_nat]
  rw [put_sem xs i _ hi]
  simp only [Option.bind_some]
  rw [put_sem _ j _ (by simpa using hj)]
  rfl

end LoomE4.Network
