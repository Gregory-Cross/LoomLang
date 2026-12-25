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
def clauses : List (List (Nat × Bool)) := [[(0, true)], [(0, false), (1, true)], [(1, false), (2, true)], [(2, false), (3, true)], [(3, false), (4, true)], [(4, false), (5, true)], [(5, false), (6, true)], [(6, false), (7, true)], [(7, false), (8, true)], [(8, false), (9, true)], [(9, false), (10, true)], [(10, false), (11, true)], [(11, false)]]
def headClauses : List (List (Nat × Bool)) := [[(0, true)], [(1, true)], [(2, true)], [(3, true)], [(4, true)], [(5, true)], [(6, true)], [(7, true)], [(8, true)], [(9, true)], [(10, true)], [(11, true)]]
def outputs : List (List (Nat × Bool)) := [[(1, true)], [(2, true)], [(3, true)], [(4, true)], [(5, true)], [(6, true)], [(7, true)], [(8, true)], [(9, true)], [(10, true)], [(11, true)], []]
def links : List Bool := [headClauses[0]! == clauses[0]!, outputs[0]! == headClauses[1]!, outputs[1]! == headClauses[2]!, outputs[2]! == headClauses[3]!, outputs[3]! == headClauses[4]!, outputs[4]! == headClauses[5]!, outputs[5]! == headClauses[6]!, outputs[6]! == headClauses[7]!, outputs[7]! == headClauses[8]!, outputs[8]! == headClauses[9]!, outputs[9]! == headClauses[10]!, outputs[10]! == headClauses[11]!, outputs[11]! == []]
def checks : List Bool := [listStep headClauses[0]! clauses[1]! outputs[0]! 0,
  listStep headClauses[1]! clauses[2]! outputs[1]! 1,
  listStep headClauses[2]! clauses[3]! outputs[2]! 2,
  listStep headClauses[3]! clauses[4]! outputs[3]! 3,
  listStep headClauses[4]! clauses[5]! outputs[4]! 4,
  listStep headClauses[5]! clauses[6]! outputs[5]! 5,
  listStep headClauses[6]! clauses[7]! outputs[6]! 6,
  listStep headClauses[7]! clauses[8]! outputs[7]! 7,
  listStep headClauses[8]! clauses[9]! outputs[8]! 8,
  listStep headClauses[9]! clauses[10]! outputs[9]! 9,
  listStep headClauses[10]! clauses[11]! outputs[10]! 10,
  listStep headClauses[11]! clauses[12]! outputs[11]! 11,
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
theorem confirmed : checks.all id = true := by decide
#print axioms confirmed
