import Shelf
namespace LoomE3.Loop477
open Card470
set_option maxRecDepth 100000
set_option maxHeartbeats 0

/-- n=s=t=1; one self-edge of zero signed cost, S=T=[1], P=[0],
    submitted walk uses the self-edge once. Its mathematical cost equals
    the shortest cost 0, but the shelf's boundedWalk requires length ≤ n−1. -/
def longZeroWalk : Value :=
  .tuple [.nat 1,.nat 1,.nat 1,
    .tuple [.tuple [.nat 1,.nat 1,.tuple [.nat 0,.nat 0]]],
    .tuple [.nat 0,.tuple [.nat 1],.tuple [.nat 1],
      .tuple [.tuple [.nat 0,.nat 0]],.tuple [.nat 1]]]

theorem longZeroWalk_refused : Returns shelf longZeroWalk
    (.case ⟨"option",2⟩ 0 .empty) ⟨2675,152⟩ :=
  returns_of_computed (n:=10000) (k:=⟨1000000,1000000⟩) rfl

theorem longZeroWalk_not_claim : ∀ p, ¬ Returns shelf longZeroWalk
    (.case ⟨"shortest",1⟩ 0 (.tuple [.nat 0,.nat 0])) p := by
  intro p h
  have he := (longZeroWalk_refused.unique h).1
  have : False := by
    have k := congrArg (fun | .case c _ _ => c.name | _ => "") he
    exact (by decide : ("option" : String) ≠ "shortest") k
  exact this

#print axioms longZeroWalk_refused
#print axioms longZeroWalk_not_claim
end LoomE3.Loop477
