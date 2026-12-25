import LoomE4.Allowance

set_option linter.unusedSimpArgs false
namespace LoomE4.Cost

/- Width is the maximum of all natural and tuple-arity widths, not sharing or written bytes. -/
mutual
  def width : Value → Nat
    | .nat n => bits n
    | .tuple fs => max (bits fs.length) (widths fs)
    | .case _ _ x => width x
  termination_by v => sizeOf v
  decreasing_by all_goals simp_wf <;> omega
  def widths : List Value → Nat
    | [] => 1
    | x::xs => max (width x) (widths xs)
  termination_by vs => sizeOf vs
  decreasing_by all_goals simp_wf <;> omega
end

theorem width_mem_list (xs : List Value) (x : Value) (h : x∈xs) : width x≤widths xs := by
  induction xs with
  | nil=>simp at h
  | cons a as ih=>
    rw [widths]
    rcases List.mem_cons.mp h with h|h
    · subst x; exact Nat.le_max_left _ _
    · exact Nat.le_trans (ih h) (Nat.le_max_right _ _)

theorem width_mem {xs : List Value} {x : Value} (h : x∈xs) : width x≤width (.tuple xs) := by
  rw [width]
  exact Nat.le_trans (width_mem_list xs x h) (Nat.le_max_right _ _)

theorem width_arity (xs : List Value) : bits xs.length≤width (.tuple xs) := by
  rw [width]; exact Nat.le_max_left _ _

def D (x : Value) : Nat := max 3 (width x)
theorem D_min (x : Value) : 3≤D x := Nat.le_max_left _ _
theorem width_le_D (x : Value) : width x≤D x := Nat.le_max_right _ _
theorem field_le_D {xs : List Value} {x : Value} (h : x∈xs) : width x≤D (.tuple xs) :=
  Nat.le_trans (width_mem h) (width_le_D _)

structure Counts where
  leaves : Nat
  internals : Nat
  rows : Nat
  deriving Repr, DecidableEq
def czero : Counts := ⟨0,0,0⟩
def coneLeaf : Counts := ⟨1,0,0⟩
def coneInternal : Counts := ⟨0,1,0⟩
def coneRow : Counts := ⟨0,0,1⟩
def cadd (a b : Counts) : Counts :=
  ⟨a.leaves+b.leaves,a.internals+b.internals,a.rows+b.rows⟩

def pcertChoice : Choice := ⟨"pcert",2⟩
def claimChoice : Choice := ⟨"claim",3⟩
/- Repeated positions count repeatedly. A malformed potential row still counts once;
    only a four-field row exposes a candidate child. -/
mutual
  def certSize : Value → Counts
    | .case c j v => if c=pcertChoice ∧ j=1 then cadd coneInternal (payloadSize v) else coneLeaf
    | _ => coneLeaf
  termination_by v => sizeOf v
  decreasing_by all_goals simp_wf <;> omega
  def payloadSize : Value → Counts
    | .tuple [_,.tuple fs] => rowsSize fs
    | _ => czero
  termination_by v => sizeOf v
  decreasing_by all_goals simp_wf <;> omega
  def rowsSize : List Value → Counts
    | [] => czero
    | x::xs => cadd (rowSize x) (rowsSize xs)
  termination_by vs => sizeOf vs
  decreasing_by all_goals simp_wf <;> omega
  def rowSize : Value → Counts
    | .tuple [_,_,_,c] => cadd coneRow (certSize c)
    | _ => coneRow
  termination_by v => sizeOf v
  decreasing_by all_goals simp_wf <;> omega
end

structure InputSize where
  D : Nat
  route : Nat
  counts : Counts
  deriving Repr, DecidableEq

def size (a : Value) : InputSize :=
  match a with
  | .tuple [_,.case c j v] =>
    if c=claimChoice ∧ j=0 then ⟨D a,0,certSize v⟩
    else if c=claimChoice ∧ j=1 then ⟨D a,1,czero⟩
    else ⟨D a,2,czero⟩
  | _ => ⟨D a,2,czero⟩

theorem size_D (a : Value) : (size a).D=D a := by
  unfold size
  split
  · split
    · rfl
    · split <;> rfl
  · rfl

def times (k : Nat) (a : Pair) : Pair := ⟨k*a.W,k*a.C⟩

structure Tariffs where
  read : Pair
  get : Pair
  length : Pair
  compare : Pair
  productCompare : Pair
  sub : Pair
  add : Pair
  mul : Pair
  divmod : Pair
  shr : Pair
  band : Pair

def tariffs (d : Nat) : Tariffs :=
  let p := bits (2*(2*d+2))
  let p' := bits (2*(3*d+2))
  let compareW := 4*d+4+4*p
  ⟨⟨1,0⟩,⟨d+2,0⟩,⟨d+1,d⟩,⟨compareW,2⟩,⟨max compareW (3*d+4+4*p'),2⟩,
    ⟨5*d+2+4*p,d⟩,⟨5*d+3+4*p,d⟩,⟨d*d+10*d+8*p,2*d⟩,
    ⟨d*d+14*d+13+8*p',2*d+4⟩,⟨3*d+2+4*bits (2*(d+2)),d⟩,
    ⟨d+4+4*bits (2*(d+3)),1⟩⟩

structure Components where
  check0 : Pair
  check1 : Pair
  check2 : Pair
  leaf : Pair
  internal : Pair
  row : Pair
  -- Individual helper-body bounds for source proof, not additional fees.
  mul : Pair
  mmul : Pair
  pow : Pair
  prod : Pair
  powbin : Pair
  powbin_end : Pair
  prod_body : Pair
  prod_end : Pair
  rows_body : Pair
  rows_end : Pair
  prime0 : Pair
  prime1 : Pair
  deriving Repr

/-- Exact frozen static count formula. The extra product comparison is charged by replacing
one ordinary comparison with the maximum envelope, not charged as another comparison. -/
def components (d : Nat) : Components :=
  let t := tariffs d
  let r := t.read
  let g := t.get
  let l := t.length
  let c := t.compare
  let e : Pair := ⟨t.productCompare.W-c.W,0⟩
  let m := times 2 r + t.mul
  let mm := times 4 r + t.mul + t.divmod + g
  let pb := times 20 r + times 3 c + t.band + t.shr
  let pe := times 3 r + c
  let p := times 5 r + times d (pb + times 2 mm) + pe
  let tb := times 15 r + times 2 c + e + t.sub
  let te := times 4 r + c
  let q := times d (tb + m) + te
  let rb := times 74 r + times 14 c + e + times 5 g + t.add + l
  let re := times 5 r + times 2 c
  let pl := times 13 r + times 4 c + l
  let pi := times 50 r + times 10 c + times 2 g + t.sub + times 2 l
  ⟨times 16 r+l+times 2 g+times 2 c,
   times 46 r+times 2 l+times 11 c+e+times 4 g+m,
   times 16 r+times 2 l+times 3 c+times 2 g,
   pl,pi+re+p,rb+m+p+q,
   m,mm,p,q,pb,pe,tb,te,rb,re,pl,pi⟩

def bound (a : Value) : Pair :=
  let s := size a
  let c := components s.D
  let b := if s.route=0 then c.check0 else if s.route=1 then c.check1 else c.check2
  b+times s.counts.leaves c.leaf+times s.counts.internals c.internal+times s.counts.rows c.row

theorem bound_prime (n cert : Value) :
    bound (.tuple [n,.case claimChoice 0 cert]) =
    let c:=components (D (.tuple [n,.case claimChoice 0 cert]))
    c.check0+times (certSize cert).leaves c.leaf+
      times (certSize cert).internals c.internal+times (certSize cert).rows c.row := by
  simp [bound,size]

-- Frozen page reader anchors. No evaluation of the checker or fitted coefficients.
end LoomE4.Cost
