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
def clauses : List (Nat × Nat) := [(1, 0), (2, 1), (4, 2), (8, 4), (16, 8), (32, 16), (64, 32), (128, 64), (256, 128), (512, 256), (1024, 512), (2048, 1024), (0, 2048)]
def headClauses : List (Nat × Nat) := [(1, 0), (2, 0), (4, 0), (8, 0), (16, 0), (32, 0), (64, 0), (128, 0), (256, 0), (512, 0), (1024, 0), (2048, 0)]
def outputs : List (Nat × Nat) := [(2, 0), (4, 0), (8, 0), (16, 0), (32, 0), (64, 0), (128, 0), (256, 0), (512, 0), (1024, 0), (2048, 0), (0, 0)]
def links : List Bool := [headClauses[0]! == clauses[0]!, outputs[0]! == headClauses[1]!, outputs[1]! == headClauses[2]!, outputs[2]! == headClauses[3]!, outputs[3]! == headClauses[4]!, outputs[4]! == headClauses[5]!, outputs[5]! == headClauses[6]!, outputs[6]! == headClauses[7]!, outputs[7]! == headClauses[8]!, outputs[8]! == headClauses[9]!, outputs[9]! == headClauses[10]!, outputs[10]! == headClauses[11]!, outputs[11]! == (0, 0)]
def checks : List Bool := [bitStep headClauses[0]! clauses[1]! outputs[0]! 0,
  bitStep headClauses[1]! clauses[2]! outputs[1]! 1,
  bitStep headClauses[2]! clauses[3]! outputs[2]! 2,
  bitStep headClauses[3]! clauses[4]! outputs[3]! 3,
  bitStep headClauses[4]! clauses[5]! outputs[4]! 4,
  bitStep headClauses[5]! clauses[6]! outputs[5]! 5,
  bitStep headClauses[6]! clauses[7]! outputs[6]! 6,
  bitStep headClauses[7]! clauses[8]! outputs[7]! 7,
  bitStep headClauses[8]! clauses[9]! outputs[8]! 8,
  bitStep headClauses[9]! clauses[10]! outputs[9]! 9,
  bitStep headClauses[10]! clauses[11]! outputs[10]! 10,
  bitStep headClauses[11]! clauses[12]! outputs[11]! 11,
  links[0]!,
  links[1]!,
  links[2]!,
  links[3]!,
  links[4]!,
  links[5]!,
  links[6]!,
  links[7]!,
  links[8]!,
  links[9]!,
  links[10]!,
  links[11]!,
  links[12]!]
theorem part0 : bitStep headClauses[0]! clauses[1]! outputs[0]! 0 = true := by decide +kernel
theorem part1 : bitStep headClauses[1]! clauses[2]! outputs[1]! 1 = true := by decide +kernel
theorem part2 : bitStep headClauses[2]! clauses[3]! outputs[2]! 2 = true := by decide +kernel
theorem part3 : bitStep headClauses[3]! clauses[4]! outputs[3]! 3 = true := by decide +kernel
theorem part4 : bitStep headClauses[4]! clauses[5]! outputs[4]! 4 = true := by decide +kernel
theorem part5 : bitStep headClauses[5]! clauses[6]! outputs[5]! 5 = true := by decide +kernel
theorem part6 : bitStep headClauses[6]! clauses[7]! outputs[6]! 6 = true := by decide +kernel
theorem part7 : bitStep headClauses[7]! clauses[8]! outputs[7]! 7 = true := by decide +kernel
theorem part8 : bitStep headClauses[8]! clauses[9]! outputs[8]! 8 = true := by decide +kernel
theorem part9 : bitStep headClauses[9]! clauses[10]! outputs[9]! 9 = true := by decide +kernel
theorem part10 : bitStep headClauses[10]! clauses[11]! outputs[10]! 10 = true := by decide +kernel
theorem part11 : bitStep headClauses[11]! clauses[12]! outputs[11]! 11 = true := by decide +kernel
theorem part12 : links[0]! = true := by decide +kernel
theorem part13 : links[1]! = true := by decide +kernel
theorem part14 : links[2]! = true := by decide +kernel
theorem part15 : links[3]! = true := by decide +kernel
theorem part16 : links[4]! = true := by decide +kernel
theorem part17 : links[5]! = true := by decide +kernel
theorem part18 : links[6]! = true := by decide +kernel
theorem part19 : links[7]! = true := by decide +kernel
theorem part20 : links[8]! = true := by decide +kernel
theorem part21 : links[9]! = true := by decide +kernel
theorem part22 : links[10]! = true := by decide +kernel
theorem part23 : links[11]! = true := by decide +kernel
theorem part24 : links[12]! = true := by decide +kernel
theorem chunks : allOK checks := And.intro part0 (And.intro part1 (And.intro part2 (And.intro part3 (And.intro part4 (And.intro part5 (And.intro part6 (And.intro part7 (And.intro part8 (And.intro part9 (And.intro part10 (And.intro part11 (And.intro part12 (And.intro part13 (And.intro part14 (And.intro part15 (And.intro part16 (And.intro part17 (And.intro part18 (And.intro part19 (And.intro part20 (And.intro part21 (And.intro part22 (And.intro part23 (And.intro part24 (True.intro)))))))))))))))))))))))))
theorem confirmed : checks.all id = true := (allOK_iff checks).mp chunks
#print axioms confirmed
