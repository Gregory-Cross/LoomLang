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
def clauses : List (Nat × Nat) := [(1, 0), (2, 1), (4, 2), (8, 4), (0, 8)]
def headClauses : List (Nat × Nat) := [(1, 0), (2, 0), (4, 0), (8, 0)]
def outputs : List (Nat × Nat) := [(2, 0), (4, 0), (8, 0), (0, 0)]
def links : List Bool := [headClauses[0]! == clauses[0]!, outputs[0]! == headClauses[1]!, outputs[1]! == headClauses[2]!, outputs[2]! == headClauses[3]!, outputs[3]! == (0, 0)]
def checks : List Bool := [bitStep headClauses[0]! clauses[1]! outputs[0]! 0,
  bitStep headClauses[1]! clauses[2]! outputs[1]! 1,
  bitStep headClauses[2]! clauses[3]! outputs[2]! 2,
  bitStep headClauses[3]! clauses[4]! outputs[3]! 3,
  links[0]!,
  links[1]!,
  links[2]!,
  links[3]!,
  links[4]!]
theorem part0 : bitStep headClauses[0]! clauses[1]! outputs[0]! 0 = true := by decide +kernel
theorem part1 : bitStep headClauses[1]! clauses[2]! outputs[1]! 1 = true := by decide +kernel
theorem part2 : bitStep headClauses[2]! clauses[3]! outputs[2]! 2 = true := by decide +kernel
theorem part3 : bitStep headClauses[3]! clauses[4]! outputs[3]! 3 = true := by decide +kernel
theorem part4 : links[0]! = true := by decide +kernel
theorem part5 : links[1]! = true := by decide +kernel
theorem part6 : links[2]! = true := by decide +kernel
theorem part7 : links[3]! = true := by decide +kernel
theorem part8 : links[4]! = true := by decide +kernel
theorem chunks : allOK checks := And.intro part0 (And.intro part1 (And.intro part2 (And.intro part3 (And.intro part4 (And.intro part5 (And.intro part6 (And.intro part7 (And.intro part8 (True.intro)))))))))
theorem confirmed : checks.all id = true := (allOK_iff checks).mp chunks
#print axioms confirmed
