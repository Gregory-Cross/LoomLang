import CodeBaseE3
import CodeProved
namespace CodeCross
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def choice (c:LoomE3.Choice) : LoomE4.Choice := ⟨c.name,c.count⟩
def choiceBack (c:LoomE4.Choice) : LoomE3.Choice := ⟨c.name,c.count⟩
mutual
  def trans : LoomE3.Value→LoomE4.Value
    | .nat n=>.nat n
    | .tuple vs=>.tuple (transList vs)
    | .case c j v=>.case (choice c) j (trans v)
  def transList : List LoomE3.Value→List LoomE4.Value
    | []=>[]
    | v::vs=>trans v::transList vs
end
mutual
  def back : LoomE4.Value→LoomE3.Value
    | .nat n=>.nat n
    | .tuple vs=>.tuple (backList vs)
    | .case c j v=>.case (choiceBack c) j (back v)
  def backList : List LoomE4.Value→List LoomE3.Value
    | []=>[]
    | v::vs=>back v::backList vs
end
mutual
  theorem back_trans (v:LoomE3.Value) : back (trans v)=v := by
    cases v with
    | nat n=>rfl
    | tuple vs=>change LoomE3.Value.tuple (backList (transList vs))=.tuple vs;rw [back_trans_list]
    | case c j v=>change LoomE3.Value.case (choiceBack (choice c)) j (back (trans v))=.case c j v;rw [back_trans];cases c;rfl
  theorem back_trans_list (vs:List LoomE3.Value) : backList (transList vs)=vs := by
    cases vs with
    | nil=>rfl
    | cons v vs=>change back (trans v)::backList (transList vs)=v::vs;rw [back_trans,back_trans_list]
end
mutual
  theorem trans_back (v:LoomE4.Value) : trans (back v)=v := by
    cases v with
    | nat n=>rfl
    | tuple vs=>change LoomE4.Value.tuple (transList (backList vs))=.tuple vs;rw [trans_back_list]
    | case c j v=>change LoomE4.Value.case (choice (choiceBack c)) j (trans (back v))=.case c j v;rw [trans_back];cases c;rfl
  theorem trans_back_list (vs:List LoomE4.Value) : transList (backList vs)=vs := by
    cases vs with
    | nil=>rfl
    | cons v vs=>change trans (back v)::transList (backList vs)=v::vs;rw [trans_back,trans_back_list]
end
theorem trans_surj (v:LoomE4.Value) : ∃ w, trans w=v := ⟨back v,trans_back v⟩
theorem trans_inj {v w:LoomE3.Value} (h:trans v=trans w) : v=w := by
  have hh:=congrArg back h
  simpa only [back_trans] using hh

theorem transList_map (vs:List LoomE3.Value) : transList vs=vs.map trans := by
  induction vs with
  | nil=>rfl
  | cons v vs ih=>change trans v::transList vs=trans v::vs.map trans;rw [ih]
theorem trans_row (w:List Nat) : trans (LoomE3.row w)=LoomE4.row w := by
  change LoomE4.Value.tuple (transList (w.map LoomE3.Value.nat))=.tuple (w.map LoomE4.Value.nat)
  rw [transList_map,List.map_map];rfl
theorem trans_rows (G:List (List Nat)) : trans (LoomE3.rows G)=LoomE4.rows G := by
  change LoomE4.Value.tuple (transList (G.map LoomE3.row))=.tuple (G.map LoomE4.row)
  rw [transList_map,List.map_map]
  simp only [Function.comp_def,trans_row]
theorem trans_question (n:Nat) (G:List (List Nat)) (d:Nat) (w l:LoomE3.Value) :
    trans (LoomE3.ShelfCode.question n G d w l)=LoomE4.ShelfCode88.question n G d (trans w) (trans l) := by
  change LoomE4.Value.tuple [.nat n,trans (LoomE3.rows G),.nat d,.nat 0,trans w,trans l]=_
  rw [trans_rows]
  rfl
theorem trans_none : trans LoomE3.Value.none=LoomE4.Value.none := rfl
theorem trans_length (v:LoomE3.Value) :
    trans ((LoomE3.lengthEvent v).2)=(LoomE4.lengthEvent (trans v)).2 := by
  cases v with
  | nat n=>rfl
  | case c j v=>rfl
  | tuple vs=>
    change LoomE4.Value.nat vs.length=.nat (transList vs).length
    rw [transList_map,List.length_map]
theorem getD_map (vs:List LoomE3.Value) (i:Nat) :
    trans ((vs[i]?).getD LoomE3.Value.none)=((transList vs)[i]?).getD LoomE4.Value.none := by
  induction vs generalizing i with
  | nil=>rfl
  | cons v vs ih=>cases i with
    | zero=>rfl
    | succ i=>exact ih i
theorem trans_get (v:LoomE3.Value) (i:Nat) :
    trans ((LoomE3.getEvent v (.nat i)).2)=(LoomE4.getEvent (trans v) (.nat i)).2 := by
  cases v with
  | nat n=>rfl
  | case c j v=>rfl
  | tuple vs=>
    change trans ((LoomE3.getEvent (.tuple vs) (.nat i)).2)=(LoomE4.getEvent (.tuple (transList vs)) (.nat i)).2
    rw [LoomE3.get_nat,LoomE4.get_nat]
    exact getD_map vs i
theorem trans_yes : trans LoomE3.ShelfCode.yes=LoomE4.ShelfCode88.yes := rfl
#print axioms back_trans
#print axioms trans_back
#print axioms trans_inj
#print axioms trans_question
#print axioms trans_get
#print axioms trans_length
end CodeCross
