import LoomE3.Value
import LoomE4.Value
/-
A value of edition 3 written as one of edition 4, sign for sign (`lift`), and the other way (`lower`). Nothing is lost either way.
-/
namespace BothEditions
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false

def choice (c:LoomE3.Choice) : LoomE4.Choice := ⟨c.name,c.count⟩
def choiceBack (c:LoomE4.Choice) : LoomE3.Choice := ⟨c.name,c.count⟩
mutual
  def lift : LoomE3.Value→LoomE4.Value
    | .nat n=>.nat n
    | .tuple vs=>.tuple (liftList vs)
    | .case c j v=>.case (choice c) j (lift v)
  def liftList : List LoomE3.Value→List LoomE4.Value
    | []=>[]
    | v::vs=>lift v::liftList vs
end
mutual
  def lower : LoomE4.Value→LoomE3.Value
    | .nat n=>.nat n
    | .tuple vs=>.tuple (lowerList vs)
    | .case c j v=>.case (choiceBack c) j (lower v)
  def lowerList : List LoomE4.Value→List LoomE3.Value
    | []=>[]
    | v::vs=>lower v::lowerList vs
end
mutual
  theorem lower_lift (v:LoomE3.Value) : lower (lift v)=v := by
    cases v with
    | nat n=>rfl
    | tuple vs=>change LoomE3.Value.tuple (lowerList (liftList vs))=.tuple vs;rw [lower_lift_list]
    | case c j v=>change LoomE3.Value.case (choiceBack (choice c)) j (lower (lift v))=.case c j v;rw [lower_lift];cases c;rfl
  theorem lower_lift_list (vs:List LoomE3.Value) : lowerList (liftList vs)=vs := by
    cases vs with
    | nil=>rfl
    | cons v vs=>change lower (lift v)::lowerList (liftList vs)=v::vs;rw [lower_lift,lower_lift_list]
end
mutual
  theorem lift_lower (v:LoomE4.Value) : lift (lower v)=v := by
    cases v with
    | nat n=>rfl
    | tuple vs=>change LoomE4.Value.tuple (liftList (lowerList vs))=.tuple vs;rw [lift_lower_list]
    | case c j v=>change LoomE4.Value.case (choice (choiceBack c)) j (lift (lower v))=.case c j v;rw [lift_lower];cases c;rfl
  theorem lift_lower_list (vs:List LoomE4.Value) : liftList (lowerList vs)=vs := by
    cases vs with
    | nil=>rfl
    | cons v vs=>change lift (lower v)::liftList (lowerList vs)=v::vs;rw [lift_lower,lift_lower_list]
end
theorem lift_surj (v:LoomE4.Value) : ∃ w, lift w=v := ⟨lower v,lift_lower v⟩
theorem lift_inj {v w:LoomE3.Value} (h:lift v=lift w) : v=w := by
  have hh:=congrArg lower h
  simpa only [lower_lift] using hh

theorem liftList_map (vs:List LoomE3.Value) : liftList vs=vs.map lift := by
  induction vs with
  | nil=>rfl
  | cons v vs ih=>change lift v::liftList vs=lift v::vs.map lift;rw [ih]

theorem lift_nat (n:Nat) : lift (.nat n)=.nat n := rfl
theorem lift_tuple (vs:List LoomE3.Value) : lift (.tuple vs)=.tuple (vs.map lift) := by rw [lift,liftList_map]
theorem lift_case (c:LoomE3.Choice) (j:Nat) (v:LoomE3.Value) : lift (.case c j v)=.case ⟨c.name,c.count⟩ j (lift v) := rfl
theorem lower_nat (n:Nat) : lower (.nat n)=.nat n := rfl
theorem lowerList_map (vs:List LoomE4.Value) : lowerList vs=vs.map lower := by
  induction vs with
  | nil=>rfl
  | cons v vs ih=>change lower v::lowerList vs=lower v::vs.map lower;rw [ih]
theorem lower_tuple (vs:List LoomE4.Value) : lower (.tuple vs)=.tuple (vs.map lower) := by rw [lower,lowerList_map]
theorem lower_case (c:LoomE4.Choice) (j:Nat) (v:LoomE4.Value) : lower (.case c j v)=.case ⟨c.name,c.count⟩ j (lower v) := rfl
end BothEditions
