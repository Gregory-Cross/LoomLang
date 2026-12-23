import ShortestShelf
import LoomE3.Total
open LoomE3 LoomE3.ShortestShelf
def ns (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def pair (a b : Nat) : Value := ns [a,b]
def graph : Value := .tuple [.tuple [.nat 1,.nat 2,pair 2 0]]
def inp (S T P ids : Value) : Value :=
 .tuple [.nat 2,.nat 1,.nat 2,graph,.tuple [.nat 0,S,T,P,ids]]
def goodS := ns [1,1]
def goodP : Value := .tuple [pair 0 0,pair 2 0]
def goodIds := ns [1]
def runResult (x : Value) : String :=
 match runFor program none 40000 (start x ⟨1000000,1000000⟩) with
 | some o => s!"{repr o.result}; paid {1000000-o.bal.W},{1000000-o.bal.C}"
 | none => "STEP LIMIT"
#eval runResult (inp goodS goodS goodP goodIds)
#eval runResult (inp (ns [1]) goodS goodP goodIds)
#eval runResult (inp (.tuple [.nat 1,.none]) goodS goodP goodIds)
#eval runResult (inp goodS goodS (.tuple [pair 0 0,.nat 2]) goodIds)
#eval runResult (inp goodS goodS goodP (.tuple [.none]))
#eval runResult (inp goodS goodS goodP (ns [0]))
#eval runResult (.nat 9)
#eval runResult (.tuple [])
#eval runResult (inp goodS goodS goodP (ns []))
