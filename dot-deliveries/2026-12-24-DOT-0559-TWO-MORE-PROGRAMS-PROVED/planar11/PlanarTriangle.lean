import PlanarRun
namespace LoomE3.ShelfPlanar
open LoomE3.FiniteRun
set_option maxRecDepth 100000
set_option maxHeartbeats 0
def triangle : Value := (.tuple [(.nat 3), (.tuple [(.tuple [(.nat 0), (.nat 1)]), (.tuple [(.nat 1), (.nat 2)]), (.tuple [(.nat 2), (.nat 0)])]), (.nat 0), (.tuple [(.tuple [(.tuple [(.nat 0), (.nat 5)]), (.tuple [(.nat 1), (.nat 2)]), (.tuple [(.nat 3), (.nat 4)])]), (.tuple [(.tuple [(.nat 0), (.nat 0), (.nat 0), (.nat 0), (.nat 1)]), (.tuple [(.nat 1), (.nat 0), (.nat 1), (.nat 0), (.nat 0)]), (.tuple [(.nat 1), (.nat 1), (.nat 0), (.nat 1), (.nat 3)]), (.tuple [(.nat 2), (.nat 0), (.nat 1), (.nat 2), (.nat 2)]), (.tuple [(.nat 2), (.nat 1), (.nat 0), (.nat 2), (.nat 5)]), (.tuple [(.nat 0), (.nat 1), (.nat 1), (.nat 1), (.nat 4)])]), (.tuple [(.tuple [(.nat 0), (.nat 2), (.nat 4)]), (.tuple [(.nat 1), (.nat 5), (.nat 3)])]), (.tuple [(.tuple [(.nat 0), (.nat 0), (.nat 3)]), (.tuple [(.nat 0), (.nat 1), (.nat 0)]), (.tuple [(.nat 0), (.nat 1), (.nat 2)])])])])
theorem triangleYes : ∃ o, Runs program none triangle ⟨1000000,1000000⟩ o ∧ o.result=.returned (.case ⟨"planar",3⟩ 0 .empty) := by
  exact finishedYesSound (fuel:=20000) (by rfl)
#print axioms triangleYes
end LoomE3.ShelfPlanar
