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

theorem longZeroWalk_refused : ∃ p, Returns shelf longZeroWalk
    (.case ⟨"truth",2⟩ 0 .empty) p :=
  ⟨_,returns_of_computed (n:=10000) (k:=⟨1000000,1000000⟩) rfl⟩

theorem longZeroWalk_not_claim : ∀ p, ¬ Returns shelf longZeroWalk
    (.case ⟨"shortest",1⟩ 0 (.tuple [.nat 0,.nat 0])) p := by
  intro p h
  obtain ⟨q,hq⟩ := longZeroWalk_refused
  have he := (hq.unique h).1
  cases he

#print axioms longZeroWalk_refused
#print axioms longZeroWalk_not_claim
end LoomE3.Loop477
