import FiniteLoop
namespace LoomE3.ShortestShelf
open CertifiedWalk
/-- Local certificate obligation: one checked edge is sufficient for these three clauses. -/
def LocalGood (q : Input) (e : Edges.Edge) : Prop :=
 (q.markS e.u → q.markS e.v) ∧ (q.markT e.v → q.markT e.u) ∧
 (q.markS e.u → q.markT e.u → q.markS e.v → q.markT e.v →
 q.pot e.v - q.pot e.u ≤ (↑e.a : Int)-(↑e.b : Int))

/-- Refined join: the three previous whole-loop premises are replaced by a local finiteEdge return obligation.
No closure of the individual finiteEdge body's proof is claimed. -/
theorem conditional_sound_r1 (q : Input) (a b : Nat)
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
    (localFiniteEdge : ∃ good : Edges.Edge → Bool, ∃ pc : Edges.Edge → Pair,
      (∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (Edges.bool (good e)) (pc e)) ∧
      (∀ e ∈ q.G, good e = true → LocalGood q e))
    (boundedWalk_sound : ∀ x y, done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]) →
      Walk q.edges q.s q.t q.path ∧ cost q.path = (↑x : Int)-(↑y : Int))
    (accepts : done checkBody [q.encode] (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  obtain ⟨g,pc,hcomp,hgood⟩ := localFiniteEdge
  have hlocal (h : done edgesFiniteBody q.edgeArgs Edges.yes) (e : Edges.Edge) (hm : e ∈ q.G) :
      LocalGood q e := hgood e hm (finiteLoopYes q g pc hcomp h e hm)
  apply conditional_sound q a b check_dispatch dispatch_finite finite_masks finite_edges finite_walk
     ?_ ?_ ?_ boundedWalk_sound accepts
  · intro h e he
    obtain ⟨f,hf,rfl⟩ := List.mem_map.1 he
    exact (hlocal h f hf).1
  · intro h e he
    obtain ⟨f,hf,rfl⟩ := List.mem_map.1 he
    exact (hlocal h f hf).2.1
  · intro h e he
    obtain ⟨f,hf,rfl⟩ := List.mem_map.1 he
    exact (hlocal h f hf).2.2
#print axioms conditional_sound_r1
end LoomE3.ShortestShelf
