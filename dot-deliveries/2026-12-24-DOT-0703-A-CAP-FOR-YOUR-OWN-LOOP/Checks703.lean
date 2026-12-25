import Countdown703
import TupleAgain703
namespace LoomE3
theorem countdown_admitted : Countdown703.program.admitted = true := by decide
theorem countdown_zero : ∃ p, Returns Countdown703.program (.nat 0) (.nat 0) p ∧
    p ≤ entryQuote.price + Countdown703.cap 0 := Countdown703.enough 0
theorem countdown_three : ∃ p, Returns Countdown703.program (.nat 3) (.nat 0) p ∧
    p ≤ entryQuote.price + Countdown703.cap 3 := Countdown703.enough 3
theorem tuple_example : ∃ p, Returns TupleSum.program (.tuple [.nat 2,.nat 3]) (.nat 5) p ∧
    p ≤ TupleSum.fullPrice [.nat 2,.nat 3] := TupleAgain703.whole_tuple [.nat 2,.nat 3]
#print axioms countdown_admitted
#print axioms countdown_zero
#print axioms countdown_three
#print axioms tuple_example
end LoomE3
