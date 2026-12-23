import LocalEdge
namespace LoomE3.ShortestShelf
open CertifiedWalk
theorem conditional_sound_r2 (q : Input) (a b : Nat)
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
    (fields : HasFields q)
    (boundedWalk_sound : ∀ x y, done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]) →
      Walk q.edges q.s q.t q.path ∧ cost q.path = (↑x : Int)-(↑y : Int))
    (accepts : done checkBody [q.encode] (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other :=
 conditional_sound_r1 q a b check_dispatch dispatch_finite finite_masks finite_edges finite_walk
   (localFiniteEdge_fromFields q fields) boundedWalk_sound accepts
#print axioms conditional_sound_r2
end LoomE3.ShortestShelf
