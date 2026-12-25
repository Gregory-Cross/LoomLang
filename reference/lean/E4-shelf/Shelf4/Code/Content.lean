import Shelf4.Content
import Shelf.Code.Proved
import Shelf4.Code.Proved
/-
Reading a field, a length, a row or a question of program 13 goes together with `lift`, which writes a value of edition 3 as one of edition 4.
-/
namespace CodeBoth
open BothEditions
set_option maxRecDepth 100000

theorem lift_row (w:List Nat) : lift (LoomE3.row w)=LoomE4.row w := by
  change LoomE4.Value.tuple (liftList (w.map LoomE3.Value.nat))=.tuple (w.map LoomE4.Value.nat)
  rw [liftList_map,List.map_map];rfl
theorem lift_rows (G:List (List Nat)) : lift (LoomE3.rows G)=LoomE4.rows G := by
  change LoomE4.Value.tuple (liftList (G.map LoomE3.row))=.tuple (G.map LoomE4.row)
  rw [liftList_map,List.map_map]
  simp only [Function.comp_def,lift_row]
theorem lift_question (n:Nat) (G:List (List Nat)) (d:Nat) (w l:LoomE3.Value) :
    lift (LoomE3.ShelfCode.question n G d w l)=LoomE4.ShelfCode.question n G d (lift w) (lift l) := by
  change LoomE4.Value.tuple [.nat n,lift (LoomE3.rows G),.nat d,.nat 0,lift w,lift l]=_
  rw [lift_rows]
  rfl
theorem lift_none : lift LoomE3.Value.none=LoomE4.Value.none := rfl
theorem lift_length (v:LoomE3.Value) :
    lift ((LoomE3.lengthEvent v).2)=(LoomE4.lengthEvent (lift v)).2 := by
  cases v with
  | nat n=>rfl
  | case c j v=>rfl
  | tuple vs=>
    change LoomE4.Value.nat vs.length=.nat (liftList vs).length
    rw [liftList_map,List.length_map]
theorem getD_map (vs:List LoomE3.Value) (i:Nat) :
    lift ((vs[i]?).getD LoomE3.Value.none)=((liftList vs)[i]?).getD LoomE4.Value.none := by
  induction vs generalizing i with
  | nil=>rfl
  | cons v vs ih=>cases i with
    | zero=>rfl
    | succ i=>exact ih i
theorem lift_get (v:LoomE3.Value) (i:Nat) :
    lift ((LoomE3.getEvent v (.nat i)).2)=(LoomE4.getEvent (lift v) (.nat i)).2 := by
  cases v with
  | nat n=>rfl
  | case c j v=>rfl
  | tuple vs=>
    change lift ((LoomE3.getEvent (.tuple vs) (.nat i)).2)=(LoomE4.getEvent (.tuple (liftList vs)) (.nat i)).2
    rw [LoomE3.get_nat,LoomE4.get_nat]
    exact getD_map vs i
theorem lift_yes : lift LoomE3.ShelfCode.yes=LoomE4.ShelfCode.yes := rfl
end CodeBoth
