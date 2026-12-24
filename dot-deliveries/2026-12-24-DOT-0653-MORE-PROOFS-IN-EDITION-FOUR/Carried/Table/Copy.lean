import Shelf4.Reading
import Carried.Table.TableMath
/-
The two definitions `read` and `change` of program 14, as they stand in any program that has them. A definition
calls itself by its place in the list of definitions, and each site carries the definition's name; so both are
arguments here. Whoever copies the two into a program of their own shows `P.defs[f]? = some (readDef n f)` by `rfl`.
-/
namespace LoomE4.TableShelf

/-- A tree as the program writes it: a leaf is `leaf.0(v)`, a fork a tuple of four. -/
def encTree : Table14.Tree Value → Value
  | .leaf v => .case ⟨"leaf",1⟩ 0 v
  | .fork a b c e => .tuple [encTree a,encTree b,encTree c,encTree e]
/-- A way: `way.1` to `way.4` for the branches 0 to 3, then `way.0(⟨⟩)`. -/
def encWay : Table14.Key → Value
  | [] => .case ⟨"way",5⟩ 0 (.tuple [])
  | i::is => .case ⟨"way",5⟩ (i.val+1) (encWay is)

/-- `read`, called n, as definition number f. -/
def readBody (n : String) (f : Nat) : List Rule :=
  [⟨[(.con1 ⟨"leaf", 1⟩ 0 .var), (.con0 ⟨"way", 5⟩ 0)], (.loc ⟨n, "found"⟩ 0)⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 1 .var)], (.call ⟨n, "go0"⟩ f [(.get ⟨n, "branch0"⟩ (.loc ⟨n, "branch0_of"⟩ 0) (.lit ⟨n, "branch0_at"⟩ (.nat 0))), (.loc ⟨n, "rest0"⟩ 1)])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 2 .var)], (.call ⟨n, "go1"⟩ f [(.get ⟨n, "branch1"⟩ (.loc ⟨n, "branch1_of"⟩ 0) (.lit ⟨n, "branch1_at"⟩ (.nat 1))), (.loc ⟨n, "rest1"⟩ 1)])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 3 .var)], (.call ⟨n, "go2"⟩ f [(.get ⟨n, "branch2"⟩ (.loc ⟨n, "branch2_of"⟩ 0) (.lit ⟨n, "branch2_at"⟩ (.nat 2))), (.loc ⟨n, "rest2"⟩ 1)])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 4 .var)], (.call ⟨n, "go3"⟩ f [(.get ⟨n, "branch3"⟩ (.loc ⟨n, "branch3_of"⟩ 0) (.lit ⟨n, "branch3_at"⟩ (.nat 3))), (.loc ⟨n, "rest3"⟩ 1)])⟩]
def readDef (n : String) (f : Nat) : Def := ⟨n, 2, .ruled (readBody n f)⟩

/-- `change`, called m, as definition number g. -/
def changeBody (m : String) (g : Nat) : List Rule :=
  [⟨[(.con1 ⟨"leaf", 1⟩ 0 .var), (.con0 ⟨"way", 5⟩ 0), .var], (.cas ⟨m, "leaf"⟩ ⟨"leaf", 1⟩ 0 (.loc ⟨m, "new_number"⟩ 1))⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 1 .var), .var], (.tup ⟨m, "fork0"⟩ [(.call ⟨m, "new0"⟩ g [(.get ⟨m, "old0"⟩ (.loc ⟨m, "old0_of"⟩ 0) (.lit ⟨m, "old0_at"⟩ (.nat 0))), (.loc ⟨m, "rest0"⟩ 1), (.loc ⟨m, "number0"⟩ 2)]), (.get ⟨m, "keep0_1"⟩ (.loc ⟨m, "keep0_1_of"⟩ 0) (.lit ⟨m, "keep0_1_at"⟩ (.nat 1))), (.get ⟨m, "keep0_2"⟩ (.loc ⟨m, "keep0_2_of"⟩ 0) (.lit ⟨m, "keep0_2_at"⟩ (.nat 2))), (.get ⟨m, "keep0_3"⟩ (.loc ⟨m, "keep0_3_of"⟩ 0) (.lit ⟨m, "keep0_3_at"⟩ (.nat 3)))])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 2 .var), .var], (.tup ⟨m, "fork1"⟩ [(.get ⟨m, "keep1_0"⟩ (.loc ⟨m, "keep1_0_of"⟩ 0) (.lit ⟨m, "keep1_0_at"⟩ (.nat 0))), (.call ⟨m, "new1"⟩ g [(.get ⟨m, "old1"⟩ (.loc ⟨m, "old1_of"⟩ 0) (.lit ⟨m, "old1_at"⟩ (.nat 1))), (.loc ⟨m, "rest1"⟩ 1), (.loc ⟨m, "number1"⟩ 2)]), (.get ⟨m, "keep1_2"⟩ (.loc ⟨m, "keep1_2_of"⟩ 0) (.lit ⟨m, "keep1_2_at"⟩ (.nat 2))), (.get ⟨m, "keep1_3"⟩ (.loc ⟨m, "keep1_3_of"⟩ 0) (.lit ⟨m, "keep1_3_at"⟩ (.nat 3)))])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 3 .var), .var], (.tup ⟨m, "fork2"⟩ [(.get ⟨m, "keep2_0"⟩ (.loc ⟨m, "keep2_0_of"⟩ 0) (.lit ⟨m, "keep2_0_at"⟩ (.nat 0))), (.get ⟨m, "keep2_1"⟩ (.loc ⟨m, "keep2_1_of"⟩ 0) (.lit ⟨m, "keep2_1_at"⟩ (.nat 1))), (.call ⟨m, "new2"⟩ g [(.get ⟨m, "old2"⟩ (.loc ⟨m, "old2_of"⟩ 0) (.lit ⟨m, "old2_at"⟩ (.nat 2))), (.loc ⟨m, "rest2"⟩ 1), (.loc ⟨m, "number2"⟩ 2)]), (.get ⟨m, "keep2_3"⟩ (.loc ⟨m, "keep2_3_of"⟩ 0) (.lit ⟨m, "keep2_3_at"⟩ (.nat 3)))])⟩,
   ⟨[.var, (.con1 ⟨"way", 5⟩ 4 .var), .var], (.tup ⟨m, "fork3"⟩ [(.get ⟨m, "keep3_0"⟩ (.loc ⟨m, "keep3_0_of"⟩ 0) (.lit ⟨m, "keep3_0_at"⟩ (.nat 0))), (.get ⟨m, "keep3_1"⟩ (.loc ⟨m, "keep3_1_of"⟩ 0) (.lit ⟨m, "keep3_1_at"⟩ (.nat 1))), (.get ⟨m, "keep3_2"⟩ (.loc ⟨m, "keep3_2_of"⟩ 0) (.lit ⟨m, "keep3_2_at"⟩ (.nat 2))), (.call ⟨m, "new3"⟩ g [(.get ⟨m, "old3"⟩ (.loc ⟨m, "old3_of"⟩ 0) (.lit ⟨m, "old3_at"⟩ (.nat 3))), (.loc ⟨m, "rest3"⟩ 1), (.loc ⟨m, "number3"⟩ 2)])])⟩]
def changeDef (m : String) (g : Nat) : Def := ⟨m, 3, .ruled (changeBody m g)⟩

theorem readDef_value {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (vs : List Value) :
    P.value f vs = (firstMatch (readBody n f) vs).bind fun r => ev P.value r.1 r.2 := value_ruled hP rfl
theorem changeDef_value {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (vs : List Value) :
    P.value g vs = (firstMatch (changeBody m g) vs).bind fun r => ev P.value r.1 r.2 := value_ruled hP rfl
end LoomE4.TableShelf
