import Lean
namespace Ordinary
def allOK : List Bool → Prop
  | [] => True
  | b :: bs => b = true ∧ allOK bs
theorem allOK_iff (bs : List Bool) : allOK bs ↔ bs.all id = true := by
  induction bs with
  | nil => simp [allOK]
  | cons b bs ih => cases b <;> simp [allOK, ih]
def graphListRow (r : List Nat) (cs : List Nat) (i : Nat) : Bool :=
  r.all (fun j => cs[i]! != cs[j]!)
def graphBitRow (r : Nat) (cs : List Nat) (i : Nat) : Bool :=
  (List.range cs.length).all (fun j => !(r.testBit j) || cs[i]! != cs[j]!)
def listStep (a b c : List (Nat × Bool)) (p : Nat) : Bool :=
  a.contains (p,true) && b.contains (p,false) &&
  (a.filter (· != (p,true)) ++ b.filter (· != (p,false))) == c
def bitStep (a b c : Nat × Nat) (p : Nat) : Bool :=
  a.1.testBit p && b.2.testBit p &&
  (((a.1 - 2^p) ||| b.1), (a.2 ||| (b.2 - 2^p))) == c
end Ordinary
open Ordinary
def cs : List Nat := [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
def rows : List (List Nat) := [[1], [0, 2], [1, 3], [2, 4], [3, 5], [4, 6], [5, 7], [6, 8], [7, 9], [8, 10], [9, 11], [10]]
def checks : List Bool := [graphListRow rows[0]! cs 0,
  graphListRow rows[1]! cs 1,
  graphListRow rows[2]! cs 2,
  graphListRow rows[3]! cs 3,
  graphListRow rows[4]! cs 4,
  graphListRow rows[5]! cs 5,
  graphListRow rows[6]! cs 6,
  graphListRow rows[7]! cs 7,
  graphListRow rows[8]! cs 8,
  graphListRow rows[9]! cs 9,
  graphListRow rows[10]! cs 10,
  graphListRow rows[11]! cs 11]
theorem confirmed : checks.all id = true := by decide
#print axioms confirmed
