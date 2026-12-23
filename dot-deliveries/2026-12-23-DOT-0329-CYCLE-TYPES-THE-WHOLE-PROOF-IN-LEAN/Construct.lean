import Std

namespace Construct

/- All labels returned by witness are ordinary naturals indexed from 1.
   The desired theorem is stated explicitly, not asserted as an axiom. -/

def IsPartition (n : Nat) (parts : List Nat) : Prop :=
  (∀ m ∈ parts, 0 < m) ∧ parts.sum = n

def IsPermutation (n : Nat) (w : List Nat) : Prop :=
  w.length = n ∧ w.Nodup ∧ (∀ i ∈ w, 1 ≤ i ∧ i ≤ n)

def value (p : List Nat) (i : Nat) : Nat := p[i-1]?.getD 0

def iter (p : List Nat) : Nat → Nat → Nat
  | 0, i => i
  | k+1, i => value p (iter p k i)

def isCycleRep (p : List Nat) (i : Nat) : Bool :=
  (List.range p.length).all fun k => i ≤ iter p k i

def cycleLen (p : List Nat) (i : Nat) : Nat :=
  (((List.range p.length).map (· + 1)).find? fun k => iter p k i == i).getD 0

def cycleType (p : List Nat) : List Nat :=
  (((List.range p.length).map (· + 1)).filter (isCycleRep p)).map (cycleLen p)

-- Each inverted pair counted once, with its first component at the head.
def inversionNumber : List Nat → Nat
  | [] => 0
  | x::xs => (xs.filter (· < x)).length + inversionNumber xs

-- A preceding value at index i supplies the descent contribution i.
def contribution (prev : Option Nat) (i x : Nat) : Nat :=
  match prev with
  | none => 0
  | some y => if y > x then i else 0

def majScan (prev : Option Nat) (i : Nat) : List Nat → Nat
  | [] => 0
  | x::xs => contribution prev i x + majScan (some x) (i+1) xs

def majorIndex (w : List Nat) : Nat := majScan none 0 w

-- A Boolean is true for a new minimum and false for a new maximum.
-- The list is in reverse time order: first bit denotes final appended value.
def intervalWord : List Bool → List Nat
  | [] => []
  | b::bs =>
    let w := intervalWord bs
    if b then w.map Nat.succ ++ [1] else w ++ [w.length+1]

inductive Point where
  | fixed : Nat → Point
  | zero : Nat → Nat → Nat → Point -- cycle length, distinct copy ID, remaining run r
  | a : Nat → Nat → Point
  | two : Nat → Bool → Point
  | b : Nat → Nat → Point
  deriving Repr, BEq, DecidableEq

-- Map exactly m ranks; equal to the old explicit list on all natural m.
def partPoints (m id : Nat) : List Point :=
  (List.range m).map fun i =>
    if m == 1 then .fixed id else if m == 2 then .two id (i != 0)
    else if i == 0 then .a m id else if i == 1 then .b m id else .zero m id (i-1)

def allPoints : List Nat → Nat → List Point
  | [], _ => []
  | m::ms, id => partPoints m id ++ allPoints ms (id+1)

-- Lexicographic key uses integers, so reversing a coordinate never saturates.
def key : Point → Int × Int × Int × Int
  | .fixed id => (0,0,0,Int.ofNat id)
  | .zero m id r => (1,-Int.ofNat r,-Int.ofNat m,Int.ofNat id)
  | .a m id => (2,-Int.ofNat m,0,Int.ofNat id)
  | .two id side => (3,Int.ofNat id,if side then 1 else 0,0)
  | .b m id => (4,Int.ofNat m,0,-Int.ofNat id)

def points (parts : List Nat) : List Point :=
  (allPoints parts 0).mergeSort (fun x y => compare (key x) (key y) != Ordering.gt)

-- For each target point, true iff its predecessor is in the decreasing block
-- of the explicit successor permutation. For a 2-block, all predecessors are
-- in that block (the pairing is reversal of the even-sized block).
def predecessorNegative : Point → Bool
  | .fixed _ => false
  | .zero m _ r => r == m-2
  | .a _ _ => false
  | .two _ _ => true
  | .b _ _ => true

def bits (parts : List Nat) : List Bool := (points parts).map predecessorNegative

def witness (parts : List Nat) : List Nat := intervalWord (bits parts)

-- This function gives one explicit candidate for every nonempty partition.
-- Unordered multiplicities of parts are compared by List.Perm.
def Target : Prop := ∀ (n : Nat) (parts : List Nat),
  0 < n → IsPartition n parts →
  IsPermutation n (witness parts) ∧ List.Perm (cycleType (witness parts)) parts ∧
  inversionNumber (witness parts) = majorIndex (witness parts)

end Construct
