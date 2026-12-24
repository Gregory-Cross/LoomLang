import Shelf.SevenChecks
namespace LoomE3.ShelfSeven
theorem reader_equal : observe program (datum 5 5) = some (.returned (.nat 0),⟨53,2⟩) := rfl
theorem reader_missing : observe program (.tuple [.nat 5]) = some (.failed 1 [.none,.nat 5,.none],⟨21,0⟩) := rfl
theorem reader_wrong : observe program (.nat 5) = some (.failed 1 [.none,.none,.none],⟨23,0⟩) := rfl
theorem reader_empty : observe program (.tuple []) = some (.failed 1 [.none,.none,.none],⟨19,0⟩) := rfl
theorem reader_spoof : observe program (.tuple [.case order 2 .empty,.nat 3]) =
    some (.failed 1 [.none,.case order 2 .empty,.nat 3],⟨20,0⟩) := rfl
#print axioms reader_equal
#print axioms reader_missing
#print axioms reader_wrong
#print axioms reader_empty
#print axioms reader_spoof
end LoomE3.ShelfSeven
