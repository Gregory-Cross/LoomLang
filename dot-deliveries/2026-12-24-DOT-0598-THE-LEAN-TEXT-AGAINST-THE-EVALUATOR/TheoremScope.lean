import LoomE4.Total
import LoomE4.Allowance
open LoomE4
def badProgram : Program := ⟨[],[],0⟩
-- This is an abstract Program constructor, deliberately not an admitted start document.
#eval (outcome badProgram none (.nat 0) ⟨10,10⟩).result
#eval (outcome badProgram none (.nat 0) ⟨10,10⟩).bal
#print axioms run_exactly_one
#print axioms account
#check run_exactly_one
#check price_independent
#check larger_allowance
#check finishes_iff_covers
