import Init
/- Projection of actual Machine's successful natural ADD macro: both operand
holders remain during the paid publication; fresh result block has no slots;
new destination ticket, then distinct later release instructions. C scratch,
actual memory allocation, event byte printer not mechanized. -/
structure Owner where
  cell : Nat
  block : Nat
  deriving DecidableEq

def refCount (b : Nat) : List Owner → Nat
  | [] => 0
  | x :: xs => (if x.block = b then 1 else 0) + refCount b xs

def bits (n : Nat) := n.log2 + 1

def quote (x y : Nat) : Nat × Nat :=
  let a := bits x; let b := bits y; let m := max a b
  let p := bits (2*(a+b+2))
  (a+b+3*(m+1)+4*p, bits (x+y))

structure St where
  owners : List Owner
  W : Nat
  C : Nat
  formed : Nat

-- Actual macro payment already checked; exact subtraction and one new owner.
def addCommit (s : St) (dst fresh x y : Nat) : St :=
  let p := quote x y
  ⟨⟨dst,fresh⟩ :: s.owners, s.W-p.1, s.C-p.2, s.formed+1⟩

theorem add_owner_old (s : St) (dst fresh x y b : Nat) (h : fresh ≠ b) :
    refCount b (addCommit s dst fresh x y).owners = refCount b s.owners := by
  simp [addCommit, refCount, h]

theorem add_owner_fresh (s : St) (dst fresh x y : Nat) (h : refCount fresh s.owners = 0) :
    refCount fresh (addCommit s dst fresh x y).owners = 1 := by
  simp [addCommit, refCount, h]

theorem add_cell_distinct (s : St) (dst fresh x y : Nat)
    (h : dst ∉ s.owners.map Owner.cell) :
    dst ∉ (addCommit s dst fresh x y).owners.tail.map Owner.cell := by
  simpa [addCommit] using h

theorem add_holders_kept (s : St) (dst fresh x y : Nat) :
    (addCommit s dst fresh x y).owners.tail = s.owners := by rfl

theorem add_price (s : St) (dst fresh x y : Nat)
    (hW : (quote x y).1 ≤ s.W) (hC : (quote x y).2 ≤ s.C) :
    (addCommit s dst fresh x y).W + (quote x y).1 = s.W ∧
    (addCommit s dst fresh x y).C + (quote x y).2 = s.C ∧
    (addCommit s dst fresh x y).formed = s.formed+1 := by
  exact ⟨Nat.sub_add_cancel hW, Nat.sub_add_cancel hC, rfl⟩

theorem positive_work (x y : Nat) : 0 < (quote x y).1 := by
  simp [quote, bits]; omega

#print axioms add_owner_old
#print axioms add_owner_fresh
#print axioms add_cell_distinct
#print axioms add_holders_kept
#print axioms add_price
#print axioms positive_work
