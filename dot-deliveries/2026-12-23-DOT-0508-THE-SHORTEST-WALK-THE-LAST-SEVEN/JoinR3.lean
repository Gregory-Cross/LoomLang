import Fields
import JoinR2
namespace LoomE3.ShortestShelf
open CertifiedWalk
/-- Six named premises, of which the precheck return extraction replaces the old field-domain premise.
The boundedWalk_sound operational assumption has been proved and removed on the typed domain. -/
theorem conditional_sound_r3 (q : Input) (a b : Nat)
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
    (precheck_returns : done checkBody [q.encode] (finiteResult a b) →
      done edgesValidBody (Edges.env q.n q.G 0) Edges.yes ∧
      done maskBody [maskVal q.S,.nat q.n] Edges.yes ∧
      done maskBody [maskVal q.T,.nat q.n] Edges.yes ∧
      done potBody [potsVal q.P,.nat q.n] Edges.yes)
    (accepts : done checkBody [q.encode] (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  obtain ⟨hg,hs,ht,hp⟩ := precheck_returns accepts
  have fields := fieldsFromPrechecks q hg hs ht hp
  exact conditional_sound_r2 q a b check_dispatch dispatch_finite finite_masks finite_edges finite_walk
    fields (boundedWalkSoundTyped q) accepts
#print axioms conditional_sound_r3
end LoomE3.ShortestShelf
