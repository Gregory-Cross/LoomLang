import Init
namespace LoomE4.OneSweep

def bit : Bool → Nat | false => 0 | true => 1

def value : List Bool → Nat
  | [] => 0
  | x::xs => bit x + 2 * value xs

def width : List Bool → Nat
  | [] => 1
  | _::xs => if xs.all (! ·) then 1 else width xs + 1

def invert (s : Bool) (d : Bool) : Bool := if s then !d else d

/-- Exactly one digit sum. The pair is (written digit, outgoing carry). -/
def column (x d c : Bool) : Bool × Bool :=
  let t := bit x + bit d + bit c
  (t % 2 == 1, t ≥ 2)

theorem column_exact (x d c : Bool) :
    bit (column x d c).1 + 2 * bit (column x d c).2 = bit x + bit d + bit c := by
  cases x <;> cases d <;> cases c <;> decide

theorem bit_bound (x : Bool) : bit x ≤ 1 := by cases x <;> decide

theorem value_bound (xs : List Bool) : value xs < 2 ^ xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    simp only [value, List.length_cons, Nat.pow_succ]
    have := bit_bound x
    omega

/-- One local binary transition. No arbitrary whole-number operand. The
buffer coordinate is its ordinal in a sweep; old/shifted are distinct
roles, not two buffer reads (shifted comes from the previous action). -/
structure ColumnEvent where
  old : Bool
  shifted : Bool
  divisor : Bool
  incoming : Bool
  written : Bool
  outgoing : Bool
  subMode : Bool
deriving Repr

structure Sweep where
  digits : List Bool
  carry : Bool
  oldTop : Bool
  sign : Bool
  actions : Nat
  events : List ColumnEvent
deriving Repr

/-- Each cons cell reads old current place and one divisor digit. The first
shift bit is in hand; old is saved for the subsequent column. The top sign
is the last output, carried in hand. The empty case is no action. -/
def sweep (subtract : Bool) : List Bool → List Bool → Bool → Bool → Bool → Sweep
  | old::olds, d::ds, prev, carry, _ =>
    let (v,c) := column prev (invert subtract d) carry
    let rest := sweep subtract olds ds old c v
    {rest with digits := v::rest.digits, actions := rest.actions + 1, events := ⟨old,prev,d,carry,v,c,subtract⟩::rest.events}
  | _, _, prev, carry, last =>
    ⟨[], carry, prev, last, 0, []⟩

def adjusted (s : Bool) (ds : List Bool) := ds.map (invert s)

theorem adjusted_value (ds : List Bool) :
    value (adjusted true ds) + value ds + 1 = 2 ^ ds.length := by
  induction ds with
  | nil => decide
  | cons d ds ih =>
    cases d <;> simp [adjusted, invert, value, bit, List.length_cons, Nat.pow_succ] at * <;> omega

theorem adjusted_false (ds : List Bool) : adjusted false ds = ds := by
  induction ds with
  | nil => rfl
  | cons d ds ih => simp only [adjusted, List.map_cons, invert, Bool.false_eq_true, ite_false] at *; rw [ih]

theorem sweep_length (s : Bool) (olds ds : List Bool) (p c l : Bool)
    (h : olds.length = ds.length) :
    (sweep s olds ds p c l).digits.length = olds.length ∧
    (sweep s olds ds p c l).actions = olds.length := by
  induction olds generalizing ds p c l with
  | nil => simp [sweep]
  | cons x xs ih =>
    cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h
      have z := ih ds x (column p (invert s d) c).2 (column p (invert s d) c).1 h
      simp only [sweep, List.length_cons]
      omega

theorem sweep_exact (s : Bool) (olds ds : List Bool) (p c l : Bool)
    (h : olds.length = ds.length) :
    value (sweep s olds ds p c l).digits +
      2 ^ olds.length * (bit (sweep s olds ds p c l).carry + bit (sweep s olds ds p c l).oldTop)
    = 2 * value olds + bit p + value (adjusted s ds) + bit c := by
  induction olds generalizing ds p c l with
  | nil =>
    cases ds with
    | nil => simp [sweep, value, adjusted]; omega
    | cons d ds => simp at h
  | cons x xs ih =>
    cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h
      have h1 := ih ds x (column p (invert s d) c).2 (column p (invert s d) c).1 h
      have h2 := column_exact p (invert s d) c
      simp only [sweep, value, adjusted, List.map_cons, List.length_cons, Nat.pow_succ]
      rw [Nat.mul_right_comm]
      unfold adjusted at h1
      omega

/-- Last bit returned by the sweep is the sign in its B-bit result. -/
def lastBit : List Bool → Bool → Bool
  | [], g => g
  | x::xs, _ => lastBit xs x

theorem sweep_sign (s : Bool) (olds ds : List Bool) (p c l : Bool)
  (h : olds.length = ds.length) :
  (sweep s olds ds p c l).sign = lastBit (sweep s olds ds p c l).digits l := by
  induction olds generalizing ds p c l with
  | nil => simp [sweep, lastBit]
  | cons x xs ih =>
    cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h
      exact ih ds x (column p (invert s d) c).2 (column p (invert s d) c).1 h

theorem lastBit_bound (xs : List Bool) (l : Bool) (h : xs ≠ []) :
  (lastBit xs l = true ↔ 2 ^ (xs.length - 1) ≤ value xs) := by
  induction xs generalizing l with
  | nil => contradiction
  | cons x xs ih =>
    cases xs with
    | nil => cases x <;> simp [lastBit, value, bit]
    | cons y ys =>
      have z := ih x (by simp)
      have hbit := bit_bound x
      simp only [lastBit, List.length_cons] at *
      rw [z]
      simp only [Nat.add_sub_cancel] 
      rw [Nat.pow_succ]
      simp only [value]
      omega

def signed (xs : List Bool) (sgn : Bool) : Int :=
  (value xs : Int) - (if sgn then ((2 ^ xs.length : Nat) : Int) else 0)


theorem value_append (xs ys : List Bool) : value (xs ++ ys) = value xs + 2 ^ xs.length * value ys := by
  induction xs with
  | nil => simp [value]
  | cons x xs ih =>
    simp only [List.cons_append, value, ih, List.length_cons, Nat.pow_succ, Nat.mul_add]
    rw [Nat.mul_right_comm]
    omega

theorem padded_value (ds : List Bool) : value (ds ++ [false]) = value ds := by
  rw [value_append]; simp [value,bit]

theorem sign_range (xs : List Bool) (b : Nat) (sgn : Bool)
    (hlen : xs.length = b+1) (hs : sgn = lastBit xs false) :
    -((2^b : Nat) : Int) ≤ signed xs sgn ∧ signed xs sgn < ((2^b : Nat) : Int) ∧
    (sgn = true ↔ signed xs sgn < 0) := by
  have hn : xs ≠ [] := by intro he; simp [he] at hlen
  have hv := value_bound xs
  have hb := lastBit_bound xs false hn
  rw [← hs, hlen, Nat.add_sub_cancel] at hb
  rw [hlen, Nat.pow_succ] at hv
  unfold signed
  rw [hlen, Nat.pow_succ]
  generalize hm : 2 ^ b = m at *
  cases sgn <;> simp only [Bool.false_eq_true, ite_false, ite_true, false_iff, true_iff] at * <;> omega

def round (ds old : List Bool) (sgn x : Bool) : Sweep :=
  sweep (!sgn) old (ds ++ [false]) x (!sgn) false

theorem round_exact (ds old : List Bool) (sgn x : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let r := round ds old sgn x
    r.digits.length = ds.length+1 ∧ r.actions = ds.length+1 ∧
    r.sign = lastBit r.digits false ∧
    signed r.digits r.sign =
      2 * signed old sgn + bit x + (if sgn then (value ds : Int) else -(value ds : Int)) ∧
    -(value ds : Int) ≤ signed r.digits r.sign ∧ signed r.digits r.sign < value ds := by
  dsimp only
  have hp : old.length = (ds++[false]).length := by simpa using hlen
  have hh := sweep_length (!sgn) old (ds++[false]) x (!sgn) false hp
  have hsign := sweep_sign (!sgn) old (ds++[false]) x (!sgn) false hp
  have he := sweep_exact (!sgn) old (ds++[false]) x (!sgn) false hp
  let r := round ds old sgn x
  change r.digits.length = old.length ∧ r.actions = old.length at hh
  change r.sign = lastBit r.digits false at hsign
  change value r.digits + 2 ^ old.length * (bit r.carry + bit r.oldTop) =
      2 * value old + bit x + value (adjusted (!sgn) (ds++[false])) + bit (!sgn) at he
  have hnlen : r.digits.length = ds.length+1 := hh.1.trans hlen
  have hh2 := sign_range old ds.length sgn hlen hs
  have hh3 := sign_range r.digits ds.length r.sign hnlen hsign
  have hv := value_bound ds
  have hx := bit_bound x
  have sub : value (adjusted true (ds++[false])) + value ds + 1 = 2 ^ (ds.length+1) := by
    have h := adjusted_value (ds++[false])
    simpa [padded_value] using h
  have add : value (adjusted false (ds++[false])) = value ds := by rw [adjusted_false,padded_value]
  change r.digits.length = ds.length+1 ∧ r.actions = ds.length+1 ∧
    r.sign = lastBit r.digits false ∧
    signed r.digits r.sign =
      2 * signed old sgn + bit x + (if sgn then (value ds : Int) else -(value ds : Int)) ∧
    -(value ds : Int) ≤ signed r.digits r.sign ∧ signed r.digits r.sign < value ds
  refine ⟨hnlen, hh.2.trans hlen, hsign, ?_⟩
  clear_value r
  unfold signed at *
  rw [hlen, Nat.pow_succ] at he lo hi hh2 ⊢
  rw [hnlen, Nat.pow_succ] at hh3 ⊢
  simp only [Nat.pow_succ] at sub
  generalize hm : 2 ^ ds.length = m at *
  cases sgn <;> cases hc : r.carry <;> cases ht : r.oldTop <;> cases hr : r.sign <;>
    simp only [hc,ht,hr,bit, Bool.not_false, Bool.not_true, Bool.false_eq_true,
       ite_false, ite_true, false_iff, true_iff, Nat.mul_add, Nat.mul_one, Nat.mul_zero,
       Nat.zero_add, Nat.add_zero, add] at * <;> omega

structure Correction where
  digits : List Bool
  carry : Bool
  actions : Nat
  events : List ColumnEvent
deriving Repr

/-- Correct into the low b places only. The divisor supplies the loop length.
Sign in hand; no read of the old top/sign place, even in the base case. -/
def correct (neg : Bool) : List Bool → List Bool → Bool → Correction
  | old::olds, d::ds, c =>
    let v := column old (if neg then d else false) c
    let rest := correct neg olds ds v.2
    ⟨v.1::rest.digits, rest.carry, rest.actions+1,
      ⟨old,old,(if neg then d else false),c,v.1,v.2,false⟩::rest.events⟩
  | _, _, c => ⟨[],c,0,[]⟩

theorem correction_count (neg : Bool) (old ds : List Bool) (c : Bool)
    (h : ds.length ≤ old.length) :
    (correct neg old ds c).digits.length = ds.length ∧
    (correct neg old ds c).actions = ds.length := by
  induction ds generalizing old c with
  | nil => cases old <;> simp [correct]
  | cons d ds ih =>
    cases old with
    | nil => simp at h
    | cons x xs =>
      have h1 : ds.length ≤ xs.length := by simpa using h
      have z := ih xs (column x (if neg then d else false) c).2 h1
      simp only [correct, List.length_cons]
      omega

theorem correction_exact (neg : Bool) (old ds : List Bool) (c : Bool)
    (h : ds.length ≤ old.length) :
    value (correct neg old ds c).digits +
      2 ^ ds.length * bit (correct neg old ds c).carry =
      value (old.take ds.length) + (if neg then value ds else 0) + bit c := by
  induction ds generalizing old c with
  | nil => cases old <;> simp [correct,value]
  | cons d ds ih =>
    cases old with
    | nil => simp at h
    | cons x xs =>
      have h1 : ds.length ≤ xs.length := by simpa using h
      have z := ih xs (column x (if neg then d else false) c).2 h1
      have h2 := column_exact x (if neg then d else false) c
      simp only [correct, value, List.length_cons, List.take_succ_cons, Nat.pow_succ]
      rw [Nat.mul_right_comm]
      cases neg <;> simp [bit] at * <;> omega

theorem low_top (old : List Bool) (b : Nat) (sgn : Bool)
   (h : old.length = b+1) (hs : sgn = lastBit old false) :
    value old = value (old.take b) + 2 ^ b * bit sgn := by
  induction b generalizing old sgn with
  | zero =>
    cases old with
    | nil => simp at h
    | cons x xs =>
      have e : xs = [] := by simpa using h
      subst xs
      simp [lastBit] at hs
      subst sgn
      simp [value]
  | succ b ih =>
    cases old with
    | nil => simp at h
    | cons x xs =>
      have hh : xs.length = b+1 := by simpa using h
      have nz : xs ≠ [] := by intro e; simp [e] at hh
      have hh2 : sgn = lastBit xs false := by
        cases xs with
        | nil => contradiction
        | cons y ys => simpa [lastBit] using hs
      have z := ih xs sgn hh hh2
      simp only [value, List.take_succ_cons, Nat.pow_succ]
      rw [Nat.mul_right_comm]
      omega

theorem correction_final (old ds : List Bool) (sgn : Bool)
    (h : old.length = ds.length + 1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let r := correct sgn old ds false
    r.digits.length = ds.length ∧ r.actions = ds.length ∧
      (value r.digits : Int) = signed old sgn + (if sgn then (value ds : Int) else 0) ∧
      value r.digits < value ds := by
  dsimp only
  have hle : ds.length ≤ old.length := by omega
  have h1 := correction_count sgn old ds false hle
  have h2 := correction_exact sgn old ds false hle
  have h3 := low_top old ds.length sgn h hs
  have h4 := sign_range old ds.length sgn h hs
  have hr := value_bound (correct sgn old ds false).digits
  rw [h1.1] at hr
  have hd := value_bound ds
  let r := correct sgn old ds false
  change value r.digits + 2 ^ ds.length * bit r.carry =
    value (old.take ds.length) + (if sgn then value ds else 0) + bit false at h2
  change value r.digits < 2 ^ ds.length at hr
  change r.digits.length = ds.length ∧ r.actions = ds.length ∧
      (value r.digits : Int) = signed old sgn + (if sgn then (value ds : Int) else 0) ∧
      value r.digits < value ds
  refine ⟨h1.1,h1.2,?_⟩
  clear_value r
  unfold signed at *
  simp only [h,Nat.pow_succ] at *
  generalize hm : 2 ^ ds.length = m at *
  cases sgn <;> cases hc : r.carry <;>
    simp only [hc, bit, Bool.false_eq_true, ite_false, ite_true, false_iff, true_iff,
      Nat.mul_one, Nat.mul_zero, Nat.add_zero] at * <;> omega


def residue (ds old : List Bool) (sgn : Bool) : Int :=
  signed old sgn + (if sgn then (value ds : Int) else 0)

def foldDigits : Int → List Bool → Int
  | v, [] => v
  | v, x::xs => foldDigits (2*v+bit x) xs

structure Output where
  q : List Bool
  r : List Bool
  actions : Nat
deriving Repr

/-- Each round takes the next external dividend bit, B single-column actions,
then one quotient action. q is the mathematical digit transcript. When kept,
its K cells are scratch; in size-only mode it is ghost output, not storage. -/
def rounds (ds : List Bool) : List Bool → List Bool → Bool → List Bool → Output
  | [], old, sgn, q =>
    let r := correct sgn old ds false
    ⟨q,r.digits,r.actions⟩
  | x::xs, old, sgn, q =>
    let s := round ds old sgn x
    let r := rounds ds xs s.digits s.sign ((!s.sign)::q)
    {r with actions := s.actions + 1 + r.actions}

theorem step_identity (ds old q : List Bool) (sgn x : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let s := round ds old sgn x
    (value ds : Int) * value ((!s.sign)::q) + residue ds s.digits s.sign =
    2*((value ds : Int) * value q + residue ds old sgn) + bit x := by
  dsimp only
  have hr := round_exact ds old sgn x hlen hs lo hi
  let r := round ds old sgn x
  change _ ∧ _ ∧ _ ∧ signed r.digits r.sign = _ ∧ _ ∧ _ at hr
  change (value ds : Int) * value ((!r.sign)::q) + residue ds r.digits r.sign = _
  clear_value r
  simp only [residue,value, Int.natCast_add, Int.natCast_mul, Int.mul_add]
  rw [show ((2 : Nat) : Int) = 2 from rfl, Int.mul_left_comm (value ds : Int) 2]
  cases hnew : r.sign <;> cases sgn <;>
    simp only [hnew, Bool.not_false, Bool.not_true, Bool.false_eq_true,
      ite_false, ite_true, bit, Int.natCast_zero, Int.natCast_one, Int.mul_zero,
      Int.mul_one, Int.zero_add, Int.add_zero] at * <;> omega

theorem rounds_proof (ds xs old q : List Bool) (sgn : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let out := rounds ds xs old sgn q
    (value ds : Int) * value out.q + value out.r =
      foldDigits ((value ds : Int) * value q + residue ds old sgn) xs ∧
    value out.r < value ds ∧ out.q.length = q.length + xs.length ∧
    out.r.length = ds.length ∧ out.actions = xs.length*(ds.length+2)+ds.length := by
  induction xs generalizing old sgn q with
  | nil =>
    have h := correction_final old ds sgn hlen hs lo hi
    simp only [rounds, foldDigits, List.length_nil, Nat.zero_mul, Nat.zero_add, Nat.add_zero, residue]
    exact ⟨by rw [h.2.2.1], h.2.2.2, True.intro, h.1, h.2.1⟩
  | cons x xs ih =>
    let s := round ds old sgn x
    have h := round_exact ds old sgn x hlen hs lo hi
    have z := step_identity ds old q sgn x hlen hs lo hi
    have m := ih s.digits ((!s.sign)::q) s.sign h.1 h.2.2.1 h.2.2.2.2.1 h.2.2.2.2.2
    let r := rounds ds xs s.digits s.sign ((!s.sign)::q)
    change _ ∧ _ ∧ _ ∧ _ ∧ _ at m
    simp only [rounds, foldDigits]
    change (value ds : Int) * value r.q + value r.r =
      foldDigits (2*((value ds : Int) * value q + residue ds old sgn)+bit x) xs ∧
      value r.r < value ds ∧ r.q.length = q.length + (x::xs).length ∧
      r.r.length = ds.length ∧ s.actions+1+r.actions = (x::xs).length*(ds.length+2)+ds.length
    refine ⟨?_, m.2.1, ?_, m.2.2.2.1, ?_⟩
    · rw [m.1,z]
    · rw [m.2.2.1]; simp; omega
    · rw [h.2.1,m.2.2.2.2,List.length_cons,Nat.add_mul]; omega

/-- Moving over the high-first prefix reads each one digit and writes one
place of the buffer. Two known leading zeros, each written by one action. -/
def load : List Bool → List Bool → List Bool
  | [], buf => buf
  | x::xs, buf => load xs (x::buf)

theorem load_eq (xs buf : List Bool) : load xs buf = xs.reverse ++ buf := by
  induction xs generalizing buf with
  | nil => rfl
  | cons x xs ih =>
    simp [load,ih,List.reverse_cons,List.append_assoc]

theorem fold_value (xs : List Bool) (v : Int) :
  foldDigits v xs = (2 ^ xs.length : Nat) * v + value xs.reverse := by
  induction xs generalizing v with
  | nil => simp [foldDigits,value]
  | cons x xs ih =>
    rw [foldDigits,ih,List.reverse_cons,value_append,List.length_reverse,List.length_cons,Nat.pow_succ]
    simp [value,Int.mul_add,Int.mul_assoc]
    omega

theorem input_prefix (pre suffix : List Bool) :
  foldDigits (value pre.reverse : Int) suffix = value ((pre++suffix).reverse) := by
  rw [fold_value,List.reverse_append,value_append,List.length_reverse]
  simp [Int.add_comm]

theorem load_sign (pre : List Bool) : lastBit (load pre [false,false]) false = false := by
  induction pre with
  | nil => rfl
  | cons x xs ih =>
    rw [load_eq,List.reverse_cons,List.append_assoc]
    have aux : ∀ (ys : List Bool) (b : Bool), lastBit (ys++[false,false]) b = false := by
      intro ys b
      induction ys generalizing b with
      | nil => rfl
      | cons y ys ih2 => exact ih2 y
    simpa only [List.append_assoc] using aux (xs.reverse ++ [x]) false

def onePass (pre suffix ds : List Bool) : Output :=
  let buf := load pre [false,false]
  let r := rounds ds suffix buf false []
  {r with actions := pre.length+2+r.actions}

/-- All inputs represented by lists whose canonical width split has b-1
prefix places, K>=1 remaining places, divisor high-bit set. -/
theorem onePass_correct (pre suffix ds : List Bool)
    (hp : pre.length+1 = ds.length) (hd : lastBit ds false = true)
    (hne : ds ≠ []) :
    let o := onePass pre suffix ds
    value ((pre++suffix).reverse) = value ds * value o.q + value o.r ∧
    value o.r < value ds ∧ o.q.length = suffix.length ∧ o.r.length = ds.length ∧
    o.actions = (ds.length+1)+suffix.length*(ds.length+2)+ds.length := by
  dsimp only
  let buf := load pre [false,false]
  have hlen : buf.length = ds.length+1 := by
    simp [buf,load_eq]; omega
  have hs : false = lastBit buf false := (load_sign pre).symm
  have hv : value buf = value pre.reverse := by
    simp [buf, load_eq,value_append,value,bit]
  have hdb := (lastBit_bound ds false hne).1 hd
  have hpb := value_bound pre.reverse
  rw [List.length_reverse] at hpb
  have hpow : ds.length-1 = pre.length := by omega
  rw [hpow] at hdb
  have lo : -(value ds : Int) ≤ signed buf false := by simp [signed]
  have hi : signed buf false < value ds := by simp [signed,hv]; omega
  have h := rounds_proof ds suffix buf [] false hlen hs lo hi
  let r := rounds ds suffix buf false []
  change (value ds : Int)*value r.q+value r.r = _ ∧ _ ∧ _ ∧ _ ∧ _ at h
  have hinput := input_prefix pre suffix
  have hstart : ((value ds : Int) * value [] + residue ds buf false) = value pre.reverse := by
    simp [residue,signed,hv,value]
  rw [hstart,hinput] at h
  change value ((pre++suffix).reverse) = value ds * value r.q + value r.r ∧
    value r.r < value ds ∧ r.q.length = suffix.length ∧ r.r.length = ds.length ∧
    pre.length+2+r.actions = _
  refine ⟨?_,h.2.1,?_,h.2.2.2.1,?_⟩
  · exact_mod_cast h.1.symm
  · simpa using h.2.2.1
  · rw [h.2.2.2.2]; omega

end LoomE4.OneSweep

namespace LoomE4.OneSweep

/-- This splitter is a cursor view of supplied, validated widths. In load
the consumed prefix is traversed once, the tail is passed unchanged. -/
def divide (n ds : List Bool) : Output :=
  onePass (n.take (ds.length-1)) (n.drop (ds.length-1)) ds

theorem divide_correct (n ds : List Bool)
    (hwidth : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let o := divide n ds
    let K := n.length-ds.length+1
    let B := ds.length+1
    value n.reverse = value ds * value o.q + value o.r ∧ value o.r < value ds ∧
    o.q.length = K ∧ o.r.length = ds.length ∧ o.actions = B+K*(B+1)+ds.length := by
  have hb : ds.length>0 := by cases ds <;> simp_all
  have hpre : (n.take (ds.length-1)).length+1 = ds.length := by
    rw [List.length_take]; omega
  have hsuf : (n.drop (ds.length-1)).length = n.length - ds.length+1 := by
    rw [List.length_drop]; omega
  have h := onePass_correct (n.take (ds.length-1)) (n.drop (ds.length-1)) ds hpre hd hne
  rw [List.take_append_drop, hsuf] at h
  exact h

/-- Nonzero significant width; zero has width 0 here. Canonical zero uses one slot. -/
def sigWidth : List Bool → Nat
  | [] => 0
  | x::xs => if sigWidth xs > 0 then sigWidth xs + 1 else bit x

def canonWidth (xs : List Bool) : Nat := max 1 (sigWidth xs)

theorem sig_bound (xs : List Bool) : sigWidth xs ≤ xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have h := bit_bound x
    simp only [sigWidth,List.length_cons]
    split <;> omega

theorem sig_value (xs : List Bool) :
    value xs < 2 ^ sigWidth xs ∧ (sigWidth xs>0 → 2^(sigWidth xs-1) ≤ value xs) := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have hx := bit_bound x
    simp only [sigWidth,value]
    split
    next h =>
      rw [Nat.pow_succ,Nat.add_sub_cancel]
      have hlow := ih.2 h
      have he : sigWidth xs = sigWidth xs-1+1 := by omega
      have hpow : 2^sigWidth xs = 2^(sigWidth xs-1)*2 := by
        calc
          _ = 2^(sigWidth xs-1+1) := congrArg (fun i : Nat => 2^i) he
          _ = _ := Nat.pow_succ ..
      omega
    next h =>
      have he : sigWidth xs = 0 := by omega
      rw [he] at ih
      cases x <;> simp [bit] at * <;> omega

theorem canonical_bounds (xs : List Bool) (h : xs ≠ []) :
    1 ≤ canonWidth xs ∧ canonWidth xs ≤ xs.length ∧ value xs < 2 ^ canonWidth xs ∧
    (value xs > 0 → 2^(canonWidth xs-1) ≤ value xs) := by
  have z := sig_value xs
  have hlen : 0 < xs.length := by cases xs <;> simp_all
  have hb := sig_bound xs
  unfold canonWidth
  by_cases he : sigWidth xs = 0
  · rw [he] at z ⊢
    simp at *
    omega
  · have hm : max 1 (sigWidth xs) = sigWidth xs := by omega
    rw [hm]
    exact ⟨by omega, hb, z.1, fun _ => z.2 (by omega)⟩

/-- Emit from lower slots; each reserved slot visited, one cell only when
within normalized width. This is the mathematical slot transcript, not allocation. -/
def emitSlots : List Bool → Nat → List Bool × Nat
  | [], _ => ([],0)
  | x::xs, w =>
    let rest := emitSlots xs (w-1)
    (if w>0 then x::rest.1 else rest.1, rest.2+1)

theorem emitSlots_exact (xs : List Bool) (w : Nat) :
    (emitSlots xs w).1 = xs.take w ∧ (emitSlots xs w).2 = xs.length := by
  induction xs generalizing w with
  | nil => simp [emitSlots]
  | cons x xs ih =>
    cases w with
    | zero => simp [emitSlots,ih]
    | succ w => simp [emitSlots,ih]

theorem trim_value (xs : List Bool) (w : Nat) (h : sigWidth xs ≤ w) :
    value (xs.take w) = value xs := by
  induction xs generalizing w with
  | nil => simp [value]
  | cons x xs ih =>
    cases w with
    | zero =>
      have hv := sig_value (x::xs)
      have he : sigWidth (x::xs) = 0 := by omega
      rw [he] at hv
      simp [value] at *
      omega
    | succ w =>
      have hh : sigWidth xs ≤ w := by
        simp only [sigWidth] at h
        split at h <;> omega
      simp [value,ih w hh]

def cloudReserve (a b : Nat) : Nat :=
  let B := b+1
  let K := a-b+1
  2*B+2*K*(B+1)+2*b+3

def dotCReserve (a b : Nat) : Nat :=
  let B := b+1
  let K := a-b+1
  4*B+2*K*(B+1)+3

theorem formula_difference (a b : Nat) : dotCReserve a b = cloudReserve a b + 2 := by
  simp [dotCReserve,cloudReserve,Nat.mul_add]
  omega

/-- A dry pass and an emission pass execute identical digit transitions.
Each of three pair cells reserves one action; each visited position, even
leading zero, is counted. Computed from actual per-pass action counts. -/
def twoPassActions (n ds : List Bool) : Nat :=
  (divide n ds).actions + (divide n ds).actions + 3

theorem twoPass_count (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    twoPassActions n ds = cloudReserve n.length ds.length := by
  dsimp [twoPassActions,cloudReserve]
  rw [(divide_correct n ds h hd hne).2.2.2.2]
  rw [Nat.mul_assoc]
  omega

/-- Retention executes one arithmetic pass, then reads K quotient slots
and b remainder slots, reserving 3 pair-cell actions. -/
def retained (n ds : List Bool) : Output :=
  let dry := divide n ds
  let q := emitSlots dry.q (canonWidth dry.q)
  let r := emitSlots dry.r (canonWidth dry.r)
  ⟨q.1,r.1,dry.actions+q.2+r.2+3⟩

theorem retained_correct (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let out := retained n ds
    let dry := divide n ds
    let K := n.length-ds.length+1
    let B := ds.length+1
    let R := n.length+4
    value out.q = value dry.q ∧ value out.r = value dry.r ∧
    dry.q.length = K ∧ dry.r.length = ds.length ∧
    out.q.length + out.r.length + 3 ≤ R ∧
    out.actions = B+K*(B+1)+ds.length+R := by
  dsimp only [retained]
  let dry := divide n ds
  have hp := divide_correct n ds h hd hne
  change _ ∧ _ ∧ dry.q.length = _ ∧ dry.r.length = _ ∧ dry.actions = _ at hp
  have eQ := emitSlots_exact dry.q (canonWidth dry.q)
  have eR := emitSlots_exact dry.r (canonWidth dry.r)
  change value (emitSlots dry.q (canonWidth dry.q)).1 = value dry.q ∧
    value (emitSlots dry.r (canonWidth dry.r)).1 = value dry.r ∧ _ ∧ _ ∧ _ ∧ _
  refine ⟨?_,?_,hp.2.2.1,hp.2.2.2.1,?_,?_⟩
  · rw [eQ.1]; exact trim_value _ _ (Nat.le_max_right _ _)
  · rw [eR.1]; exact trim_value _ _ (Nat.le_max_right _ _)
  · rw [eQ.1,eR.1,List.length_take,List.length_take]
    have := hp.2.2.1
    have := hp.2.2.2.1
    omega
  · rw [eQ.2,eR.2,hp.2.2.1,hp.2.2.2.1,hp.2.2.2.2]; omega

end LoomE4.OneSweep

namespace LoomE4.OneSweep

structure NotedCorrection where
  result : Correction
  high : Nat
deriving Repr

/-- Width field updated in the same low-column action. place is a
cursor, high records highest one so far (zero if none). No scan to find it. -/
def correctNote (neg : Bool) : List Bool → List Bool → Bool → Nat → Nat → NotedCorrection
  | old::olds, d::ds, c, place, high =>
    let v := column old (if neg then d else false) c
    let rest := correctNote neg olds ds v.2 (place+1) (if v.1 then place+1 else high)
    ⟨⟨v.1::rest.result.digits,rest.result.carry,rest.result.actions+1,
     ⟨old,old,(if neg then d else false),c,v.1,v.2,false⟩::rest.result.events⟩,rest.high⟩
  | _, _, c, _, high => ⟨⟨[],c,0,[]⟩,high⟩

theorem correctNote_exact (neg : Bool) (old ds : List Bool) (c : Bool) (place high : Nat) :
    let out := correctNote neg old ds c place high
    out.result = correct neg old ds c ∧
    out.high = if sigWidth out.result.digits > 0 then place + sigWidth out.result.digits else high := by
  induction ds generalizing old c place high with
  | nil => cases old <;> simp [correctNote,correct,sigWidth]
  | cons d ds ih =>
    cases old with
    | nil => simp [correctNote,correct,sigWidth]
    | cons x xs =>
      let v := column x (if neg then d else false) c
      let r := correctNote neg xs ds v.2 (place+1) (if v.1 then place+1 else high)
      have h := ih xs v.2 (place+1) (if v.1 then place+1 else high)
      change r.result = correct neg xs ds v.2 ∧ r.high = (if sigWidth r.result.digits>0 then place+1+sigWidth r.result.digits else if v.1 then place+1 else high) at h
      change (⟨v.1::r.result.digits,r.result.carry,r.result.actions+1,
        ⟨x,x,(if neg then d else false),c,v.1,v.2,false⟩::r.result.events⟩ : Correction) = _ ∧ _
      constructor
      · rw [show correct neg (x::xs) (d::ds) c =
                 ⟨v.1::(correct neg xs ds v.2).digits,
                    (correct neg xs ds v.2).carry,
                    (correct neg xs ds v.2).actions+1,
                    ⟨x,x,(if neg then d else false),c,v.1,v.2,false⟩::(correct neg xs ds v.2).events⟩ from rfl, h.1]
      · change r.high = if sigWidth (v.1::r.result.digits)>0 then place+sigWidth (v.1::r.result.digits) else high
        rw [h.2]
        clear_value r
        clear_value v
        simp only [sigWidth]
        by_cases hh : sigWidth r.result.digits > 0
        · simp [hh]
          omega
        · have hz : sigWidth r.result.digits = 0 := by omega
          cases v.1 <;> simp [hz,bit]

structure NotedOutput where
  result : Output
  qw : Nat
  rwid : Nat
deriving Repr

/-- On quotient action, the q transcript gains its next low bit; if a one
has occurred, width increments, otherwise its width is the new bit.
This is equivalent to recording the first one position with a countdown. -/
def roundsNote (ds : List Bool) : List Bool → List Bool → Bool → List Bool → Nat → NotedOutput
  | [], old, sgn, q, qw =>
    let r := correctNote sgn old ds false 0 0
    ⟨⟨q,r.result.digits,r.result.actions⟩,qw,r.high⟩
  | x::xs, old, sgn, q, qw =>
    let s := round ds old sgn x
    let z := !s.sign
    let next := if qw>0 then qw+1 else bit z
    let r := roundsNote ds xs s.digits s.sign (z::q) next
    {r with result := {r.result with actions := s.actions+1+r.result.actions}}

theorem roundsNote_exact (ds xs old q : List Bool) (sgn : Bool) (qw : Nat)
  (hw : qw = sigWidth q) :
  let out := roundsNote ds xs old sgn q qw
  out.result = rounds ds xs old sgn q ∧ out.qw = sigWidth out.result.q ∧
    out.rwid = sigWidth out.result.r := by
  induction xs generalizing old sgn q qw with
  | nil =>
    have h := correctNote_exact sgn old ds false 0 0
    simp only [roundsNote,rounds,h.1, hw, true_and]
    have hh := h.2
    rw [h.1] at hh
    simp only [Nat.zero_add] at hh
    split at hh <;> omega
  | cons x xs ih =>
    let s := round ds old sgn x
    let z := !s.sign
    let w := if qw>0 then qw+1 else bit z
    have hnext : w = sigWidth (z::q) := by simp only [w,hw,sigWidth]
    have hh := ih s.digits (z::q) s.sign w hnext
    simp only [roundsNote,rounds]
    change _ ∧ _ ∧ _ at hh
    change { (roundsNote ds xs s.digits s.sign (z::q) w).result with
               actions := s.actions+1+(roundsNote ds xs s.digits s.sign (z::q) w).result.actions } =
              { (rounds ds xs s.digits s.sign (z::q)) with
               actions := s.actions+1+(rounds ds xs s.digits s.sign (z::q)).actions } ∧ _ ∧ _
    rw [hh.1]
    exact ⟨rfl, by simpa only [hh.1] using hh.2.1, by simpa only [hh.1] using hh.2.2⟩

def divideNote (n ds : List Bool) : NotedOutput :=
  let pre := n.take (ds.length-1)
  let suffix := n.drop (ds.length-1)
  let buf := load pre [false,false]
  let r := roundsNote ds suffix buf false [] 0
  {r with result := {r.result with actions := pre.length+2+r.result.actions}}

theorem divideNote_exact (n ds : List Bool) :
    let r := divideNote n ds
    r.result = divide n ds ∧ r.qw = sigWidth r.result.q ∧ r.rwid = sigWidth r.result.r := by
  dsimp [divideNote,divide,onePass]
  have h := roundsNote_exact ds (n.drop (ds.length-1)) (load (n.take (ds.length-1)) [false,false]) [] false 0 rfl
  rw [h.1]
  exact ⟨rfl,by simpa only [h.1] using h.2.1,by simpa only [h.1] using h.2.2⟩

def retainedNote (n ds : List Bool) : Output :=
  let dry := divideNote n ds
  let q := emitSlots dry.result.q (max 1 dry.qw)
  let r := emitSlots dry.result.r (max 1 dry.rwid)
  ⟨q.1,r.1,dry.result.actions+q.2+r.2+3⟩

theorem retainedNote_eq (n ds : List Bool) : retainedNote n ds = retained n ds := by
  have h := divideNote_exact n ds
  dsimp only [retainedNote, retained, canonWidth]
  dsimp only at h
  rw [h.2.1,h.2.2,h.1]

end LoomE4.OneSweep

namespace LoomE4.OneSweep

/-- Trace equations are checked on the actual digit events emitted by the
recursive definitions, not a formula-generated list of generic ticks. -/
def ColumnEvent.localOK (e : ColumnEvent) : Prop :=
  column e.shifted (invert e.subMode e.divisor) e.incoming = (e.written,e.outgoing)

theorem sweep_trace (s : Bool) (old ds : List Bool) (p c l : Bool) :
  let r := sweep s old ds p c l
  r.events.length = r.actions ∧ r.events.map ColumnEvent.written = r.digits ∧
    ∀ e ∈ r.events, e.localOK := by
  induction old generalizing ds p c l with
  | nil => cases ds <;> simp [sweep]
  | cons x xs ih =>
    cases ds with
    | nil => simp [sweep]
    | cons d ds =>
      have h := ih ds x (column p (invert s d) c).2 (column p (invert s d) c).1
      simp only [sweep,List.length_cons,List.map_cons,List.cons.injEq, true_and]
      refine ⟨by omega,h.2.1,?_⟩
      intro e he
      rw [List.mem_cons] at he
      rcases he with he|he
      · subst e; rfl
      · exact h.2.2 e he

theorem correction_trace (s : Bool) (old ds : List Bool) (c : Bool) :
  let r := correct s old ds c
  r.events.length = r.actions ∧ r.events.map ColumnEvent.written = r.digits ∧
    ∀ e ∈ r.events, e.localOK := by
  induction ds generalizing old c with
  | nil => cases old <;> simp [correct]
  | cons d ds ih =>
    cases old with
    | nil => simp [correct]
    | cons x xs =>
      have h := ih xs (column x (if s then d else false) c).2
      simp only [correct,List.length_cons,List.map_cons,List.cons.injEq,true_and]
      refine ⟨by omega,h.2.1,?_⟩
      intro e he
      rw [List.mem_cons] at he
      rcases he with he|he
      · subst e; rfl
      · exact h.2.2 e he

/-- Column ordinal determines the single buffer read/write address.
Top divisor zero is implicit; first shift bit reads n, others use the
previous-old register. Correction columns use one old current bit.
The trace is proof data, not additional scratch allocated by the schedule. -/
inductive Action where
  | loadZero
  | loadDigit (digit : Bool)
  | ripple (first top : Bool) (e : ColumnEvent)
  | quotient (digit : Bool)
  | remainder (negative : Bool) (e : ColumnEvent)
  | pairCell
deriving Repr

/-- Tagging consecutive sweep columns: cursor moves one place each time. -/
def tagRipple : List ColumnEvent → Bool → List Action
  | [], _ => []
  | e::es, first => .ripple first es.isEmpty e :: tagRipple es false

theorem tagRipple_length (es : List ColumnEvent) (f : Bool) :
  (tagRipple es f).length = es.length := by
  induction es generalizing f with
  | nil => rfl
  | cons e es ih => simp [tagRipple,ih]

def roundActions (ds : List Bool) : List Bool → List Bool → Bool → List Action
  | [], old, sgn => (correct sgn old ds false).events.map (Action.remainder sgn)
  | x::xs, old, sgn =>
    let s := round ds old sgn x
    tagRipple s.events true ++ [.quotient (!s.sign)] ++ roundActions ds xs s.digits s.sign

theorem roundActions_count (ds xs old q : List Bool) (sgn : Bool) :
  (roundActions ds xs old sgn).length = (rounds ds xs old sgn q).actions := by
  induction xs generalizing old sgn q with
  | nil =>
    simp only [roundActions,rounds,List.length_map]
    exact (correction_trace sgn old ds false).1
  | cons x xs ih =>
    let s := round ds old sgn x
    have h := sweep_trace (!sgn) old (ds++[false]) x (!sgn) false
    have z := ih s.digits ((!s.sign)::q) s.sign
    simp only [roundActions,rounds,List.length_append,List.length_cons,List.length_nil,tagRipple_length]
    have h1 : s.events.length = s.actions := h.1
    change s.events.length+1+(roundActions ds xs s.digits s.sign).length = _
    rw [h1,z]

def passActions (n ds : List Bool) : List Action :=
  let pre := n.take (ds.length-1)
  let rest := n.drop (ds.length-1)
  [.loadZero,.loadZero] ++ pre.map Action.loadDigit ++ roundActions ds rest (load pre [false,false]) false

theorem passActions_count (n ds : List Bool) :
  (passActions n ds).length = (divide n ds).actions := by
  simp only [passActions,divide,onePass,List.length_append,List.length_map,List.length_cons,List.length_nil,roundActions_count _ _ _ []]
  omega

def wholeActions (n ds : List Bool) : List Action :=
  passActions n ds ++ passActions n ds ++ [.pairCell,.pairCell,.pairCell]

theorem wholeActions_count (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    (wholeActions n ds).length = cloudReserve n.length ds.length ∧
    ∀ t : Nat, ((wholeActions n ds).take t).length ≤ cloudReserve n.length ds.length := by
  have he := twoPass_count n ds h hd hne
  unfold twoPassActions at he
  have hz : (wholeActions n ds).length = cloudReserve n.length ds.length := by
    simpa [wholeActions,passActions_count,Nat.add_assoc] using he
  exact ⟨hz, fun t => by rw [List.length_take,hz]; omega⟩

end LoomE4.OneSweep

namespace LoomE4.OneSweep

theorem highest_one_width (xs : List Bool) (l : Bool)
    (hn : xs ≠ []) (h : lastBit xs l = true) : sigWidth xs = xs.length := by
  induction xs generalizing l with
  | nil => contradiction
  | cons x xs ih =>
    cases xs with
    | nil =>
      change x = true at h
      subst x
      decide
    | cons y ys =>
      have hz := ih x (by simp) h
      rw [sigWidth,hz]; simp

/-- Canonical low-first input: zero has one (zero) digit; otherwise
highest supplied bit is one. Thus the length is the true binary width. -/
theorem canonical_input (xs : List Bool)
    (hc : xs=[false] ∨ (xs ≠ [] ∧ lastBit xs false = true)) :
  canonWidth xs = xs.length := by
  rcases hc with h|⟨h1,h2⟩
  · subst xs; decide
  · unfold canonWidth
    rw [highest_one_width xs false h1 h2]
    cases xs <;> simp_all

/-- Width field has enough places for each cursor and logical result,
given validated a>=b>=1 and p sufficient for 2(a+b+2). -/
theorem field_capacity (a b p : Nat)
    (ha : b ≤ a) (hb : b≥1) (hp : 2*(a+b+2) < 2^p) :
    a < 2^p ∧ b+1 < 2^p ∧ a-b+1 < 2^p ∧ a+4 < 2^p := by omega

theorem local_state_capacity (sgn prev d c old : Bool) :
    (bit sgn*4+bit prev+bit d+bit c)*2+bit old < 16 := by
  have h1 := bit_bound sgn
  have h2 := bit_bound prev
  have h3 := bit_bound d
  have h4 := bit_bound c
  have h5 := bit_bound old
  omega

/-- A prefix overwrite leaves B logical positions: processed output
prefix and untouched old suffix. No shifted whole value needs storage. -/
theorem overwrite_capacity (B j : Nat) (hj : j≤B) :
  j+(B-j)=B := by omega

/-- Positive short branch control: widths a<b and canonical top divisor;
copy n, write zero quotient, then pair. This is not the long formula. -/
def shortDivision (n : List Bool) : Output :=
  ⟨[false],n.reverse,n.length+4⟩

theorem shortDivision_correct (n ds : List Bool)
    (h : n.length < ds.length) (hn : ds ≠ []) (hd : lastBit ds false = true) :
    value n.reverse = value ds * value (shortDivision n).q + value (shortDivision n).r ∧
    value (shortDivision n).r < value ds := by
  have hl := (lastBit_bound ds false hn).1 hd
  have hv := value_bound n.reverse
  rw [List.length_reverse] at hv
  have hp : 2^n.length ≤ 2^(ds.length-1) := Nat.pow_le_pow_right (by decide) (by omega)
  simp [shortDivision,value,bit]
  omega

end LoomE4.OneSweep

namespace LoomE4.OneSweep

def qTrace : List Action → List Bool
  | [] => []
  | .quotient x::xs => x::qTrace xs
  | _::xs => qTrace xs

def rTrace : List Action → List Bool
  | [] => []
  | .remainder _ e::xs => e.written::rTrace xs
  | _::xs => rTrace xs

theorem qTrace_append (a b : List Action) : qTrace (a++b)=qTrace a++qTrace b := by
  induction a with
  | nil => rfl
  | cons x xs ih => cases x <;> simp [qTrace,ih]

theorem rTrace_append (a b : List Action) : rTrace (a++b)=rTrace a++rTrace b := by
  induction a with
  | nil => rfl
  | cons x xs ih => cases x <;> simp [rTrace,ih]

theorem qTrace_tag (es : List ColumnEvent) (f : Bool) : qTrace (tagRipple es f)=[] := by
  induction es generalizing f with
  | nil => rfl
  | cons e es ih => simp [tagRipple,qTrace,ih]

theorem rTrace_tag (es : List ColumnEvent) (f : Bool) : rTrace (tagRipple es f)=[] := by
  induction es generalizing f with
  | nil => rfl
  | cons e es ih => simp [tagRipple,rTrace,ih]

theorem qTrace_correction (es : List ColumnEvent) (f : Bool) :
    qTrace (es.map (Action.remainder f))=[] := by
  induction es with
  | nil => rfl
  | cons e es ih => simp [qTrace,ih]

theorem rTrace_correction (es : List ColumnEvent) (f : Bool) :
    rTrace (es.map (Action.remainder f))=es.map ColumnEvent.written := by
  induction es with
  | nil => rfl
  | cons e es ih => simp [rTrace,ih]

theorem roundActions_decode (ds xs old q : List Bool) (sgn : Bool) :
  let trace := roundActions ds xs old sgn
  let out := rounds ds xs old sgn q
  out.q = (qTrace trace).reverse ++ q ∧ out.r = rTrace trace := by
  induction xs generalizing old sgn q with
  | nil =>
    simp [roundActions,rounds,qTrace_correction,rTrace_correction,(correction_trace sgn old ds false).2.1]
  | cons x xs ih =>
    let s := round ds old sgn x
    have h := ih s.digits ((!s.sign)::q) s.sign
    simp only [roundActions,rounds,qTrace_append,rTrace_append,qTrace_tag,rTrace_tag,
      qTrace,rTrace,List.nil_append,List.reverse_cons,List.append_assoc,List.singleton_append]
    exact h

theorem qTrace_load (xs : List Bool) : qTrace (xs.map Action.loadDigit)=[] := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [qTrace,ih]

theorem rTrace_load (xs : List Bool) : rTrace (xs.map Action.loadDigit)=[] := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [rTrace,ih]

theorem passActions_decode (n ds : List Bool) :
  (divide n ds).q = (qTrace (passActions n ds)).reverse ∧
  (divide n ds).r = rTrace (passActions n ds) := by
  simp only [divide,onePass,passActions,qTrace_append,rTrace_append,qTrace_load,rTrace_load,
    qTrace,rTrace,List.nil_append]
  simpa using roundActions_decode ds (n.drop (ds.length-1)) (load (n.take (ds.length-1)) [false,false]) [] false

theorem retained_normalized (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let dry := divide n ds
    let out := retainedNote n ds
    out.q.length = canonWidth dry.q ∧ out.r.length = canonWidth dry.r := by
  dsimp only
  rw [retainedNote_eq]
  have hp := divide_correct n ds h hd hne
  let dry := divide n ds
  change _ ∧ _ ∧ dry.q.length = _ ∧ dry.r.length = _ ∧ _ at hp
  have hq : dry.q ≠ [] := by intro he; rw [he] at hp; simp at hp
  have hr : dry.r ≠ [] := by
    intro e
    have z := hp.2.2.2.1
    rw [e] at z
    cases ds with
    | nil => exact hne rfl
    | cons d ds => simp at z
  have qb := canonical_bounds dry.q hq
  have rb := canonical_bounds dry.r hr
  change (emitSlots dry.q (canonWidth dry.q)).1.length = canonWidth dry.q ∧
    (emitSlots dry.r (canonWidth dry.r)).1.length = canonWidth dry.r
  rw [(emitSlots_exact _ _).1,(emitSlots_exact _ _).1,List.length_take,List.length_take]
  omega

structure SizeOnly where
  qw : Nat
  rwid : Nat
  actions : Nat
deriving Repr

/-- Erased size pass: no quotient list is retained. Width/carry/sign in
fields; only current B-bit logical buffer and the unconsumed input view. -/
def roundsSize (ds : List Bool) : List Bool → List Bool → Bool → Nat → SizeOnly
  | [], old, sgn, qw =>
    let r := correctNote sgn old ds false 0 0
    ⟨qw,r.high,r.result.actions⟩
  | x::xs, old, sgn, qw =>
    let s := round ds old sgn x
    let z := !s.sign
    let next := if qw>0 then qw+1 else bit z
    let r := roundsSize ds xs s.digits s.sign next
    {r with actions := s.actions+1+r.actions}

theorem size_erasure (ds xs old q : List Bool) (sgn : Bool) (qw : Nat) :
  let x := roundsSize ds xs old sgn qw
  let y := roundsNote ds xs old sgn q qw
  x.qw = y.qw ∧ x.rwid = y.rwid ∧ x.actions = y.result.actions := by
  induction xs generalizing old sgn q qw with
  | nil => simp [roundsSize,roundsNote]
  | cons x xs ih =>
    let s := round ds old sgn x
    let z := !s.sign
    let w := if qw>0 then qw+1 else bit z
    have h := ih s.digits (z::q) s.sign w
    simp only [roundsSize,roundsNote]
    exact ⟨h.1,h.2.1,congrArg (s.actions+1+·) h.2.2⟩

def divideSize (n ds : List Bool) : SizeOnly :=
  let pre := n.take (ds.length-1)
  let r := roundsSize ds (n.drop (ds.length-1)) (load pre [false,false]) false 0
  {r with actions := pre.length+2+r.actions}

theorem divideSize_exact (n ds : List Bool) :
    let x := divideSize n ds
    let y := divideNote n ds
    x.qw = y.qw ∧ x.rwid = y.rwid ∧ x.actions = y.result.actions := by
  dsimp only [divideSize,divideNote]
  have h := size_erasure ds (n.drop (ds.length-1)) (load (n.take (ds.length-1)) [false,false]) [] false 0
  exact ⟨h.1,h.2.1,congrArg ((n.take (ds.length-1)).length+2+·) h.2.2⟩

end LoomE4.OneSweep
