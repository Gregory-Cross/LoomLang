import LoomE3.Programs.Shortest.ShelfSound
open LoomE3 LoomE3.ShortestShelf
def ns (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def pair (a b : Nat) : Value := ns [a,b]
def e (u v a b : Nat) : Value := .tuple [.nat u,.nat v,pair a b]
def G := [e 1 2 5 0,e 1 2 2 0,e 2 2 0 0,e 2 3 0 1,e 1 4 0 0,e 4 4 0 1,e 5 5 0 2,e 5 3 0 0]
def mode (n s t : Nat) (g : List Value) (cert : Value) : Value :=
 .tuple [.nat n,.nat s,.nat t,.tuple g,cert]
def finiteCert (ids : List Nat) : Value :=
 .tuple [.nat 0,ns [1,1,1,1,0],ns [1,1,1,0,1],.tuple [pair 0 0,pair 2 0,pair 1 0,pair 0 0,pair 0 0],ns ids]
def report (q : Value) : String :=
 let grant : Pair := ⟨1000000,1000000⟩
 match runFor program none 40000 (start q grant) with
 | some o => s!"{repr o.result}; paid {grant.W-o.bal.W},{grant.C-o.bal.C}"
 | none => "STEP LIMIT"
-- All three phenomena in reader's graph, then discard an optional zero cycle.
#eval report (mode 5 1 3 G (finiteCert [2,4]))
#eval report (mode 5 1 3 G (finiteCert [2,3,4]))
#eval report (mode 5 1 3 G (finiteCert [2,3,3,3,4]))
-- Correct no-path, a false mask for reachable target.
#eval report (mode 3 1 3 [e 1 2 1 0] (.tuple [.nat 1,ns [1,1,0]]))
#eval report (mode 3 1 3 [e 1 2 1 0,e 2 3 0 0] (.tuple [.nat 1,ns [1,1,0]]))
-- Relevant negative cycle, then replace by zero.
#eval report (mode 3 1 3 [e 1 2 1 0,e 2 2 0 1,e 2 3 0 0] (.tuple [.nat 2,.nat 2,ns [1],ns [2],ns [3]]))
#eval report (mode 3 1 3 [e 1 2 1 0,e 2 2 0 0,e 2 3 0 0] (.tuple [.nat 2,.nat 2,ns [1],ns [2],ns [3]]))
-- Reader's boundary: one vertex and no edges / zero / strict negative.
#eval report (mode 1 1 1 [] (.tuple [.nat 0,ns [1],ns [1],.tuple [pair 0 0],ns []]))
#eval report (mode 1 1 1 [e 1 1 0 0] (.tuple [.nat 0,ns [1],ns [1],.tuple [pair 0 0],ns []]))
#eval report (mode 1 1 1 [e 1 1 0 1] (.tuple [.nat 2,.nat 1,ns [],ns [1],ns []]))
#eval report (mode 1 1 1 [] (.tuple [.nat 1,ns [1]]))
