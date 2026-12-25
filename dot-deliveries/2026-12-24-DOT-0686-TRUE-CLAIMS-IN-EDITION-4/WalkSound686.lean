import WalkTrue686
import OldBack686
namespace TrueClaims686
open BothEditions
open LoomE3.CertifiedWalk
theorem walk_sound_e4 (q:LoomE3.ShortestShelf.Input)(a b:Nat)
    {σ:LoomE4.Schedule}{k:LoomE4.Pair}{o:LoomE4.Outcome}
    (h:LoomE4.Runs walkProgram σ (lift q.encode) k o)
    (hy:o.result=.returned (lift (LoomE3.ShortestShelf.finiteResult a b))) :
    Walk q.edges q.s q.t q.path ∧ cost q.path=(↑a:Int)-↑b ∧
       ∀ other, Walk q.edges q.s q.t other → cost q.path≤cost other := by
  have hv:=LoomE4.value_of_run h hy
  change (OldBridge686.program LoomE3.ShortestShelf.program).value LoomE3.ShortestShelf.program.entry
      ([q.encode].map lift) = some (lift (LoomE3.ShortestShelf.finiteResult a b)) at hv
  have h3:=OldBridge686.old_value_back walk_plain686 hv
  simp only [lower_lift] at h3
  exact LoomE3.ShortestShelf.finiteMath q a b ((LoomE3.ShortestShelf.finiteWholeValue q a b).1 h3)
#print axioms walk_sound_e4
end TrueClaims686
