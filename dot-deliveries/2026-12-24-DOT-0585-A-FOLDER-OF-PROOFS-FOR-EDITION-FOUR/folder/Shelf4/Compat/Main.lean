import Shelf4.Compat.Input
namespace LoomE3.Pell576
open Classical
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 3000000
set_option linter.unusedSimpArgs false
def inputV (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) : Value :=
 .tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple (rs.map pv)]
noncomputable def mainModel : Value→Option Value
  | .tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per] =>
    if mode≤2 ∧ 0<a0 ∧ floorBound d a0 ∧ 0<per.length then
      program.value 5 (loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y)
    else some no
  | _ => some no
theorem main_typed (d x y mode a0:Nat) (per:List Value) :
    program.value 6 [.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]] =
    mainModel (.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]) := by
  simpa only [mainModel,floorBound,loopArgs,and_assoc] using LoomE3.ShelfPell.main_value d x y mode a0 per
#print axioms main_typed
end LoomE3.Pell576
