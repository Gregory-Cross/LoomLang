import LoomE4.Edition3.Same
import Carried.Double
import Carried.Difference
namespace LoomE4
theorem old06 : Edition3.oldProgram ShelfDouble.program=true := by decide +kernel
theorem old07 : Edition3.oldProgram ShelfDifference.program=true := by decide +kernel
theorem lift06 : ∃ p : Edition3.Program,p.up=ShelfDouble.program := Edition3.up_onto _ old06
theorem lift07 : ∃ p : Edition3.Program,p.up=ShelfDifference.program := Edition3.up_onto _ old07
#print axioms old06
#print axioms old07
#print axioms lift06
#print axioms lift07
end LoomE4
