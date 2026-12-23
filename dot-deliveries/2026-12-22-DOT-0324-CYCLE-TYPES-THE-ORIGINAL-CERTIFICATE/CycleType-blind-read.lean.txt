import Std

/- Statement alone. No external library; the theorem below is a proposition,
   not a theorem declaration until a proof of every obligation is supplied. -/
namespace CycleType

def IsPartition (n : Nat) (parts : List Nat) : Prop :=
  (∀ m ∈ parts, 0 < m) ∧ parts.sum = n

def IsPermutation (n : Nat) (p : List Nat) : Prop :=
  p.length = n ∧ p.Nodup ∧ (∀ i ∈ p, 1 ≤ i ∧ i ≤ n)

-- p stores values p(1), ..., p(n); default 0 is unreachable on valid indices.
def value (p : List Nat) (i : Nat) : Nat := p[i-1]?.getD 0

def iter (p : List Nat) : Nat → Nat → Nat
  | 0, i => i
  | k+1, i => value p (iter p k i)

def inversionNumber (p : List Nat) : Nat :=
  ((List.range p.length).map fun i =>
    ((List.range p.length).filter fun j => i < j && p[i]?.getD 0 > p[j]?.getD 0).length).sum

def majorIndex (p : List Nat) : Nat :=
  ((List.range p.length).filter fun i => 0 < i && value p i > value p (i+1)).sum

-- Exactly one representative per valid finite permutation orbit: its least label.
def isCycleRep (p : List Nat) (i : Nat) : Bool :=
  (List.range p.length).all fun k => i ≤ iter p k i

def cycleLen (p : List Nat) (i : Nat) : Nat :=
  (((List.range p.length).map (· + 1)).find? fun k => iter p k i == i).getD 0

def cycleType (p : List Nat) : List Nat :=
  (((List.range p.length).map (· + 1)).filter (isCycleRep p)).map (cycleLen p)

-- The mathematical target, not asserted as a proved theorem in this file.
def Target : Prop :=
  ∀ (n : Nat) (parts : List Nat), 0 < n → IsPartition n parts →
    ∃ p : List Nat, IsPermutation n p ∧ List.Perm (cycleType p) parts ∧
      inversionNumber p = majorIndex p

-- Tiny direct checks, reduced inside the kernel (not native_decide).
example : inversionNumber [2,3,1] = 2 := by decide
example : majorIndex [2,3,1] = 2 := by decide
example : cycleType [2,3,1] = [3] := by decide
example : cycleType [2,1,6,3,4,5] = [2,4] := by decide
example : inversionNumber [2,1,6,3,4,5] = majorIndex [2,1,6,3,4,5] := by decide

end CycleType
