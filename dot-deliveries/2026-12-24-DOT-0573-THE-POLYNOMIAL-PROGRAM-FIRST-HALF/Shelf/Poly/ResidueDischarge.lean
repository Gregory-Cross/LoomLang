import Shelf.Poly.Residue
import Shelf.Poly.IntListDischarge
import Shelf.Poly.RemInt
namespace LoomE3.Poly12.IntList
open Generated
theorem remLaw (a : Int) (p : Nat) (hp : 0<p) :
  program.value 23 [z a,.nat p] = some (.nat (intRes a p)) := by
  rw [sameZ]; exact remIntVal a p hp
theorem actualRes (as : List Int) (p : Nat) (hp : 0<p) :
    program.value 26 [pl as,.nat p] = some (LoomE3.Poly12.nl (as.map fun a=>intRes a p)) :=
  resVal remLaw as p hp
#print axioms actualRes
end LoomE3.Poly12.IntList
