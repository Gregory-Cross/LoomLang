import Shelf.Poly.IntListMath
import Shelf.Poly.SignedMore
namespace LoomE3.Poly12.IntList
open Generated
theorem sameZ (a : Int) : z a = LoomE3.Poly12.z a := by cases a <;> rfl
theorem sizeLaw (a : Int) : program.value 0 [z a] = some (.nat a.natAbs) := by rw [sameZ]; exact sizeIntVal a
theorem addLaw (a b : Int) : program.value 2 [z a,z b] = some (z (a+b)) := by rw [sameZ,sameZ,sameZ]; exact addIntVal a b
theorem mulLaw (a b : Int) : program.value 7 [z a,z b] = some (z (a*b)) := by rw [sameZ,sameZ,sameZ]; exact mulIntVal a b
theorem cmpLaw (a b : Int) : program.value 3 [z a,z b] =
    some (.case order (if a<b then 0 else if a=b then 1 else 2) .empty) := by
  rw [sameZ,sameZ]; exact cmpIntVal a b

theorem actualCons (a : Int) (as : List Int) :
    program.value 16 [z a,pl as] = some (pl (consP a as)) := consVal sizeLaw a as

theorem actualAdd (as bs : List Int) :
    program.value 17 [pl as,pl bs] = some (pl (addP as bs)) := addVal sizeLaw addLaw as bs

theorem actualScale (as : List Int) (b : Int) :
    program.value 18 [pl as,z b] = some (pl (scaleP b as)) := scaleVal sizeLaw mulLaw as b

theorem actualMul (as bs : List Int) :
    program.value 19 [pl as,pl bs] = some (pl (mulP as bs)) := mulVal sizeLaw addLaw mulLaw as bs

theorem actualShift (as : List Int) :
    program.value 21 [pl as] = some (pl (shiftP as)) := shiftVal sizeLaw addLaw mulLaw as

theorem actualEq (as bs : List Int) :
    program.value 20 [pl as,pl bs] = some (.nat (if as=bs then 1 else 0)) := eqVal cmpLaw as bs

#print axioms actualCons
#print axioms actualAdd
#print axioms actualScale
#print axioms actualMul
#print axioms actualShift
#print axioms actualEq
end LoomE3.Poly12.IntList
