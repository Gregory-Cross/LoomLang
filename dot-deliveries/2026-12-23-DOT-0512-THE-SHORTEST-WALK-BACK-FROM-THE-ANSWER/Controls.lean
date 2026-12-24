import ShortestShelf
import LoomE3.Total
open LoomE3 LoomE3.ShortestShelf
def ns (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def pair (a b : Nat) : Value := ns [a,b]
def e (u v a b : Nat) : Value := .tuple [.nat u,.nat v,pair a b]
def input (n s t : Nat) (G : List Value) (S T : List Nat) (P : List Value) (ids : List Nat) : Value :=
 .tuple [.nat n,.nat s,.nat t,.tuple G,.tuple [.nat 0,ns S,ns T,.tuple P,ns ids]]
def out (q : Value) (grant : Pair := ⟨1000000,1000000⟩) : String :=
 match runFor program none 40000 (start q grant) with
 | some o => s!"{repr o.result}; paid {grant.W-o.bal.W},{grant.C-o.bal.C}"
 | none => "STEP LIMIT"
def cheap := input 2 1 2 [e 1 2 2 0,e 1 2 1 0] [1,1] [1,1] [pair 0 0,pair 1 0] [2]
def expensive := input 2 1 2 [e 1 2 2 0,e 1 2 1 0] [1,1] [1,1] [pair 0 0,pair 2 0] [1]
def empty := input 2 1 1 [e 1 1 0 0] [1,0] [1,0] [pair 0 0,pair 0 0] []
def negative := input 3 1 3 [e 1 2 0 3,e 2 3 1 0,e 1 3 4 0] [1,1,1] [1,1,1] [pair 0 0,pair 0 3,pair 0 2] [1,2]
def badCycle := input 2 1 1 [e 1 1 0 1] [1,0] [1,0] [pair 0 0,pair 0 0] []
def shortMask := input 2 1 2 [e 1 2 1 0] [1] [1,1] [pair 0 0,pair 1 0] [1]
#eval out cheap
#eval out expensive
#eval out empty
#eval out negative
#eval out badCycle
#eval out shortMask
