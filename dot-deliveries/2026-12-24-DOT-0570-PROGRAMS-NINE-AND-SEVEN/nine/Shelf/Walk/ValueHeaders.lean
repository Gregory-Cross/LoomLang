import Shelf.Walk.ValueTrichotomy
namespace LoomE3.ShortestShelf
open CertifiedWalk LoomE3.ShortestExist
theorem bound_shelfShortestRun (q : Input) (a b : Nat) {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ q.encode k o)
    (hy : o.result = .returned (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := shelfShortestRun q a b hr hy
#print axioms bound_shelfShortestRun
theorem bound_shelfNoPathRun (q : Input) {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ (encodeCert q (noPathCert q)) k o)
    (hy : o.result = .returned noPathResult) :
    ¬ LoomE3.ShortestExist.Reach q.edges q.s q.t := shelfNoPathRun q hr hy
#print axioms bound_shelfNoPathRun
theorem bound_shelfNegativeRun (q : Input) (v : Nat) (pre cyc post : List Nat)
    {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ (encodeCert q (negativeCert v pre cyc post)) k o)
    (hy : o.result = .returned unboundedResult) :
    ∀ B : Int, ∃ ws, CertifiedWalk.Walk q.edges q.s q.t ws ∧ CertifiedWalk.cost ws < B := shelfNegativeRun q v pre cyc post hr hy
#print axioms bound_shelfNegativeRun
theorem bound_graphTrichotomy (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true) :
    (finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (noPathAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (negativeAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t) := graphTrichotomy G n s t hs ht hg
#print axioms bound_graphTrichotomy
end LoomE3.ShortestShelf
