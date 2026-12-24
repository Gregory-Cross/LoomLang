import Shelf.Walk.ShortestShelf
import Shelf.Walk.WalkMath
namespace LoomE3.ShortestShelf
open CertifiedWalk
structure Input where
  n : Nat
  s : Nat
  t : Nat
  G : List Edges.Edge
  S : List Nat
  T : List Nat
  P : List (Nat × Nat)
  ids : List Nat

def maskVal (a : List Nat) : Value := .tuple (a.map Value.nat)
def potsVal (a : List (Nat × Nat)) : Value :=
  .tuple (a.map fun x => .tuple [.nat x.1, .nat x.2])
def Input.graph (q : Input) : Value := .tuple (q.G.map Edges.Edge.value)
def Input.cert (q : Input) : Value :=
  .tuple [.nat 0, maskVal q.S, maskVal q.T, potsVal q.P, maskVal q.ids]
def Input.encode (q : Input) : Value :=
  .tuple [.nat q.n, .nat q.s, .nat q.t, q.graph, q.cert]
def Input.args (q : Input) : List Value :=
  [q.graph, .nat q.n, .nat q.G.length, .nat q.s, .nat q.t, q.cert]
def Input.edgeArgs (q : Input) : List Value :=
  [q.graph, .nat q.G.length, .nat 0, maskVal q.S, maskVal q.T, potsVal q.P]
def Input.walkArgs (q : Input) : List Value :=
  [q.graph, .nat q.G.length, maskVal q.ids, .nat (q.n-1), .nat q.s]
def Input.edges (q : Input) : List CertifiedWalk.Edge :=
  q.G.map fun e => ⟨e.u,e.v,(↑e.a : Int)-(↑e.b : Int)⟩
def Input.markS (q : Input) (u : Nat) : Prop := q.S[u-1]? = some 1
def Input.markT (q : Input) (u : Nat) : Prop := q.T[u-1]? = some 1
def Input.pot (q : Input) (u : Nat) : Int :=
  match q.P[u-1]? with | some (a,b) => (↑a : Int)-(↑b : Int) | none => 0
def Input.path (q : Input) : List CertifiedWalk.Edge :=
  q.ids.filterMap fun i => q.edges[i-1]?
def finiteResult (a b : Nat) : Value := .case ⟨"shortest",1⟩ 0 (.tuple [.nat a,.nat b])
end LoomE3.ShortestShelf
