import ShortestShelf
import WalkMath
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
def done (e : Expr) (env : List Value) (v : Value) : Prop := ∃ p, Computes program env e v p

/-- The mathematical conclusion of the actual shelf finite result, conditional on the explicitly
named helper return obligations. These hypotheses are not axioms: no proof of them is claimed.
The input is the well-typed finite certificate representation, not arbitrary malformed inputs. -/
theorem conditional_sound (q : Input) (a b : Nat)
    (check_dispatch : done checkBody [q.encode] (finiteResult a b) →
      done dispatchBody q.args (finiteResult a b))
    (dispatch_finite : done dispatchBody q.args (finiteResult a b) →
      done finiteBody q.args (finiteResult a b))
    (finite_masks : done finiteBody q.args (finiteResult a b) → q.markS q.s ∧ q.markT q.t)
    (finite_edges : done finiteBody q.args (finiteResult a b) →
      done edgesFiniteBody q.edgeArgs Edges.yes)
    (finite_walk : done finiteBody q.args (finiteResult a b) →
      ∃ x y, done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]) ∧
        (↑x : Int)-(↑y : Int) = q.pot q.t - q.pot q.s ∧
        (↑a : Int)-(↑b : Int) = q.pot q.t - q.pot q.s)
    (edgesFinite_forward : done edgesFiniteBody q.edgeArgs Edges.yes →
      ∀ e ∈ q.edges, q.markS e.u → q.markS e.v)
    (edgesFinite_backward : done edgesFiniteBody q.edgeArgs Edges.yes →
      ∀ e ∈ q.edges, q.markT e.v → q.markT e.u)
    (edgesFinite_ineq : done edgesFiniteBody q.edgeArgs Edges.yes →
      ∀ e ∈ q.edges, q.markS e.u → q.markT e.u → q.markS e.v → q.markT e.v →
        q.pot e.v - q.pot e.u ≤ e.w)
    (boundedWalk_sound : ∀ x y, done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]) →
      Walk q.edges q.s q.t q.path ∧ cost q.path = (↑x : Int)-(↑y : Int))
    (accepts : done checkBody [q.encode] (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  have hf := dispatch_finite (check_dispatch accepts)
  have he := finite_edges hf
  obtain ⟨hs,ht⟩ := finite_masks hf
  obtain ⟨x,y,hw,htight,hresult⟩ := finite_walk hf
  obtain ⟨walk,hcost⟩ := boundedWalk_sound x y hw
  have hfinal : cost q.path = q.pot q.t - q.pot q.s := hcost.trans htight
  exact ⟨walk,hfinal.trans hresult.symm,shortest (edgesFinite_forward he)
    (edgesFinite_backward he) (edgesFinite_ineq he) walk hs ht hfinal⟩

#print axioms conditional_sound
end LoomE3.ShortestShelf
