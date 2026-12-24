import Shelf.Poly.MainExtract
import Shelf.Poly.ResidueDischarge
import Shelf.Poly.Ladder
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 8000000
set_option linter.unusedSimpArgs false

def lowerOK (p : Nat) : List Int → Bool
  | [] => true
  | [_] => true
  | a::b::as => intRes a p == 0 && lowerOK p (b::as)

theorem lowerVal (p : Nat) (hp : 0<p) (a : Int) (as : List Int) :
  program.value 24 [pl (a::as), .nat p] =
    some (.nat (if lowerOK p (a::as) then 1 else 0)) := by
  induction as generalizing a with
  | nil =>
    rw [f_eisenlower_value,body_f_eisenlower]; read
    simp [pl_cons,pl,vl,Value.empty,lengthEvent,getEvent,qNatEq,cmp_nat,lowerOK]
  | cons b bs ih =>
    rw [f_eisenlower_value,body_f_eisenlower]; read
    simp [pl_cons,lengthEvent,getEvent,qNatEq,cmp_nat,bridge,remLaw a p hp,ih,lowerOK]
    by_cases h : intRes a p=0 <;> simp [h,cmp_nat,bridge]
    exact ih b

#print axioms lowerVal
end LoomE3.Poly12.IntList
