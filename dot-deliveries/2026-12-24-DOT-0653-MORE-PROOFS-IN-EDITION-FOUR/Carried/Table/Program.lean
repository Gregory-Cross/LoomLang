import Shelf4.Reading
namespace LoomE4.TableShelf
open LoomE4
set_option maxRecDepth 10000
def body_main : Expr :=
  (.call ⟨"main", "go"⟩ 3 [(.call ⟨"main", "changed"⟩ 2 [(.call ⟨"main", "new"⟩ 1 [(.get ⟨"main", "levels"⟩ (.loc ⟨"main", "levels_of"⟩ 0) (.lit ⟨"main", "levels_at"⟩ (.nat 0))), (.lit ⟨"main", "blank"⟩ (.case ⟨"leaf", 1⟩ 0 (.nat 0)))]), (.get ⟨"main", "changes"⟩ (.loc ⟨"main", "changes_of"⟩ 0) (.lit ⟨"main", "changes_at"⟩ (.nat 1)))]), (.get ⟨"main", "places"⟩ (.loc ⟨"main", "places_of"⟩ 0) (.lit ⟨"main", "places_at"⟩ (.nat 2))), (.lit ⟨"main", "start"⟩ (.nat 0))])
def def_main : Def := ⟨"main", 1, .plain body_main⟩

def body_zeros : Expr :=
  (.caseOf ⟨"zeros", "look"⟩ (.prim ⟨"zeros", "test"⟩ .compare (.loc ⟨"zeros", "levels1"⟩ 0) (.lit ⟨"zeros", "none_left"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.loc ⟨"zeros", "done"⟩ 2))] (some (.call ⟨"zeros", "again"⟩ 1 [(.prim ⟨"zeros", "fewer"⟩ .sub (.loc ⟨"zeros", "levels2"⟩ 0) (.lit ⟨"zeros", "by_one"⟩ (.nat 1))), (.tup ⟨"zeros", "fork"⟩ [(.loc ⟨"zeros", "tree0"⟩ 1), (.loc ⟨"zeros", "tree1"⟩ 1), (.loc ⟨"zeros", "tree2"⟩ 1), (.loc ⟨"zeros", "tree3"⟩ 1)])])))
def def_zeros : Def := ⟨"zeros", 2, .plain body_zeros⟩

def body_writes : List Rule :=
  [⟨[.var, (.con0 ⟨"list", 2⟩ 0)], (.loc ⟨"writes", "done"⟩ 0)⟩, ⟨[.var, (.con1 ⟨"list", 2⟩ 1 .var)], (.call ⟨"writes", "again"⟩ 2 [(.call ⟨"writes", "next"⟩ 5 [(.loc ⟨"writes", "tree1"⟩ 0), (.get ⟨"writes", "way"⟩ (.loc ⟨"writes", "way_of"⟩ 1) (.lit ⟨"writes", "way_at"⟩ (.nat 0))), (.get ⟨"writes", "number"⟩ (.loc ⟨"writes", "number_of"⟩ 1) (.lit ⟨"writes", "number_at"⟩ (.nat 1)))]), (.get ⟨"writes", "rest"⟩ (.loc ⟨"writes", "rest_of"⟩ 1) (.lit ⟨"writes", "rest_at"⟩ (.nat 2)))])⟩]
def def_writes : Def := ⟨"writes", 2, .ruled body_writes⟩

def body_reads : List Rule :=
  [⟨[.var, (.con0 ⟨"list", 2⟩ 0), .var], (.loc ⟨"reads", "done"⟩ 1)⟩, ⟨[.var, (.con1 ⟨"list", 2⟩ 1 .var), .var], (.call ⟨"reads", "again"⟩ 3 [(.loc ⟨"reads", "tree1"⟩ 0), (.get ⟨"reads", "rest"⟩ (.loc ⟨"reads", "rest_of"⟩ 1) (.lit ⟨"reads", "rest_at"⟩ (.nat 1))), (.prim ⟨"reads", "more"⟩ .add (.loc ⟨"reads", "sum1"⟩ 2) (.call ⟨"reads", "found"⟩ 4 [(.loc ⟨"reads", "tree2"⟩ 0), (.get ⟨"reads", "way"⟩ (.loc ⟨"reads", "way_of"⟩ 1) (.lit ⟨"reads", "way_at"⟩ (.nat 0)))]))])⟩]
def def_reads : Def := ⟨"reads", 3, .ruled body_reads⟩

def body_read : List Rule :=
  [⟨[(.con1 ⟨"leaf", 1⟩ 0 .var), (.con0 ⟨"way", 5⟩ 0)], (.loc ⟨"read", "found"⟩ 0)⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 1 .var)], (.call ⟨"read", "go0"⟩ 4 [(.get ⟨"read", "branch0"⟩ (.loc ⟨"read", "branch0_of"⟩ 0) (.lit ⟨"read", "branch0_at"⟩ (.nat 0))), (.loc ⟨"read", "rest0"⟩ 1)])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 2 .var)], (.call ⟨"read", "go1"⟩ 4 [(.get ⟨"read", "branch1"⟩ (.loc ⟨"read", "branch1_of"⟩ 0) (.lit ⟨"read", "branch1_at"⟩ (.nat 1))), (.loc ⟨"read", "rest1"⟩ 1)])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 3 .var)], (.call ⟨"read", "go2"⟩ 4 [(.get ⟨"read", "branch2"⟩ (.loc ⟨"read", "branch2_of"⟩ 0) (.lit ⟨"read", "branch2_at"⟩ (.nat 2))), (.loc ⟨"read", "rest2"⟩ 1)])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 4 .var)], (.call ⟨"read", "go3"⟩ 4 [(.get ⟨"read", "branch3"⟩ (.loc ⟨"read", "branch3_of"⟩ 0) (.lit ⟨"read", "branch3_at"⟩ (.nat 3))), (.loc ⟨"read", "rest3"⟩ 1)])⟩]
def def_read : Def := ⟨"read", 2, .ruled body_read⟩

def body_change : List Rule :=
  [⟨[(.con1 ⟨"leaf", 1⟩ 0 .var), (.con0 ⟨"way", 5⟩ 0), .var], (.cas ⟨"change", "leaf"⟩ ⟨"leaf", 1⟩ 0 (.loc ⟨"change", "new_number"⟩ 1))⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 1 .var), .var], (.tup ⟨"change", "fork0"⟩ [(.call ⟨"change", "new0"⟩ 5 [(.get ⟨"change", "old0"⟩ (.loc ⟨"change", "old0_of"⟩ 0) (.lit ⟨"change", "old0_at"⟩ (.nat 0))), (.loc ⟨"change", "rest0"⟩ 1), (.loc ⟨"change", "number0"⟩ 2)]), (.get ⟨"change", "keep0_1"⟩ (.loc ⟨"change", "keep0_1_of"⟩ 0) (.lit ⟨"change", "keep0_1_at"⟩ (.nat 1))), (.get ⟨"change", "keep0_2"⟩ (.loc ⟨"change", "keep0_2_of"⟩ 0) (.lit ⟨"change", "keep0_2_at"⟩ (.nat 2))), (.get ⟨"change", "keep0_3"⟩ (.loc ⟨"change", "keep0_3_of"⟩ 0) (.lit ⟨"change", "keep0_3_at"⟩ (.nat 3)))])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 2 .var), .var], (.tup ⟨"change", "fork1"⟩ [(.get ⟨"change", "keep1_0"⟩ (.loc ⟨"change", "keep1_0_of"⟩ 0) (.lit ⟨"change", "keep1_0_at"⟩ (.nat 0))), (.call ⟨"change", "new1"⟩ 5 [(.get ⟨"change", "old1"⟩ (.loc ⟨"change", "old1_of"⟩ 0) (.lit ⟨"change", "old1_at"⟩ (.nat 1))), (.loc ⟨"change", "rest1"⟩ 1), (.loc ⟨"change", "number1"⟩ 2)]), (.get ⟨"change", "keep1_2"⟩ (.loc ⟨"change", "keep1_2_of"⟩ 0) (.lit ⟨"change", "keep1_2_at"⟩ (.nat 2))), (.get ⟨"change", "keep1_3"⟩ (.loc ⟨"change", "keep1_3_of"⟩ 0) (.lit ⟨"change", "keep1_3_at"⟩ (.nat 3)))])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 3 .var), .var], (.tup ⟨"change", "fork2"⟩ [(.get ⟨"change", "keep2_0"⟩ (.loc ⟨"change", "keep2_0_of"⟩ 0) (.lit ⟨"change", "keep2_0_at"⟩ (.nat 0))), (.get ⟨"change", "keep2_1"⟩ (.loc ⟨"change", "keep2_1_of"⟩ 0) (.lit ⟨"change", "keep2_1_at"⟩ (.nat 1))), (.call ⟨"change", "new2"⟩ 5 [(.get ⟨"change", "old2"⟩ (.loc ⟨"change", "old2_of"⟩ 0) (.lit ⟨"change", "old2_at"⟩ (.nat 2))), (.loc ⟨"change", "rest2"⟩ 1), (.loc ⟨"change", "number2"⟩ 2)]), (.get ⟨"change", "keep2_3"⟩ (.loc ⟨"change", "keep2_3_of"⟩ 0) (.lit ⟨"change", "keep2_3_at"⟩ (.nat 3)))])⟩, ⟨[.var, (.con1 ⟨"way", 5⟩ 4 .var), .var], (.tup ⟨"change", "fork3"⟩ [(.get ⟨"change", "keep3_0"⟩ (.loc ⟨"change", "keep3_0_of"⟩ 0) (.lit ⟨"change", "keep3_0_at"⟩ (.nat 0))), (.get ⟨"change", "keep3_1"⟩ (.loc ⟨"change", "keep3_1_of"⟩ 0) (.lit ⟨"change", "keep3_1_at"⟩ (.nat 1))), (.get ⟨"change", "keep3_2"⟩ (.loc ⟨"change", "keep3_2_of"⟩ 0) (.lit ⟨"change", "keep3_2_at"⟩ (.nat 2))), (.call ⟨"change", "new3"⟩ 5 [(.get ⟨"change", "old3"⟩ (.loc ⟨"change", "old3_of"⟩ 0) (.lit ⟨"change", "old3_at"⟩ (.nat 3))), (.loc ⟨"change", "rest3"⟩ 1), (.loc ⟨"change", "number3"⟩ 2)])])⟩]
def def_change : Def := ⟨"change", 3, .ruled body_change⟩

def program : Program := ⟨[⟨"leaf", 1⟩, ⟨"way", 5⟩, ⟨"list", 2⟩], [def_main, def_zeros, def_writes, def_reads, def_read, def_change], 0⟩
theorem main_value (vs : List Value) : program.value 0 vs = ev program.value vs body_main :=
  value_plain (d := def_main) rfl rfl

theorem zeros_value (vs : List Value) : program.value 1 vs = ev program.value vs body_zeros :=
  value_plain (d := def_zeros) rfl rfl

theorem writes_value (vs : List Value) : program.value 2 vs = ((firstMatch body_writes vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := def_writes) rfl rfl

theorem reads_value (vs : List Value) : program.value 3 vs = ((firstMatch body_reads vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := def_reads) rfl rfl

theorem read_value (vs : List Value) : program.value 4 vs = ((firstMatch body_read vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := def_read) rfl rfl

theorem change_value (vs : List Value) : program.value 5 vs = ((firstMatch body_change vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := def_change) rfl rfl
end LoomE4.TableShelf
