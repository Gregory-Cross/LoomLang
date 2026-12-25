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
def rows : List (Nat) := [2, 5, 10, 20, 40, 80, 160, 320, 640, 1280, 2560, 1024]
def checks : List Bool := [graphBitRow rows[0]! cs 0,
  graphBitRow rows[1]! cs 1,
  graphBitRow rows[2]! cs 2,
  graphBitRow rows[3]! cs 3,
  graphBitRow rows[4]! cs 4,
  graphBitRow rows[5]! cs 5,
  graphBitRow rows[6]! cs 6,
  graphBitRow rows[7]! cs 7,
  graphBitRow rows[8]! cs 8,
  graphBitRow rows[9]! cs 9,
  graphBitRow rows[10]! cs 10,
  graphBitRow rows[11]! cs 11]
theorem part0 : graphBitRow rows[0]! cs 0 = true := by decide +kernel
theorem part1 : graphBitRow rows[1]! cs 1 = true := by decide +kernel
theorem part2 : graphBitRow rows[2]! cs 2 = true := by decide +kernel
theorem part3 : graphBitRow rows[3]! cs 3 = true := by decide +kernel
theorem part4 : graphBitRow rows[4]! cs 4 = true := by decide +kernel
theorem part5 : graphBitRow rows[5]! cs 5 = true := by decide +kernel
theorem part6 : graphBitRow rows[6]! cs 6 = true := by decide +kernel
theorem part7 : graphBitRow rows[7]! cs 7 = true := by decide +kernel
theorem part8 : graphBitRow rows[8]! cs 8 = true := by decide +kernel
theorem part9 : graphBitRow rows[9]! cs 9 = true := by decide +kernel
theorem part10 : graphBitRow rows[10]! cs 10 = true := by decide +kernel
theorem part11 : graphBitRow rows[11]! cs 11 = true := by decide +kernel
theorem chunks : allOK checks := And.intro part0 (And.intro part1 (And.intro part2 (And.intro part3 (And.intro part4 (And.intro part5 (And.intro part6 (And.intro part7 (And.intro part8 (And.intro part9 (And.intro part10 (And.intro part11 (True.intro))))))))))))
theorem confirmed : checks.all id = true := (allOK_iff checks).mp chunks
#print axioms confirmed
