import Shelf4.Meaning
/-
The program of `examples/23-refutation`, as the audit compares it with that file. Definitions are numbered by place, and a variable by its
distance to the innermost binder. T holds the clauses ⟨p, q⟩ and after them the steps ⟨p, q, number, number, …⟩.

 0 clauses  the first i entries of T are pairs of numbers
 1 follows  step k follows from earlier clauses, from place j of its row c on; p are the variables taken to be false so far, q those to be
  true
 2 steps    every step from k to the first without a literal follows
 3 next     after a step: 1 if it had no literal, or the next step; ⟨k⟩ if it didn't follow
 4 begin    after the look at the clauses: the steps, or 0
 5 main     the entry: a pair ⟨m, T⟩
-/
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
namespace LoomE4.Refute
def body_clauses : Expr := (.caseOf ⟨"clauses", "s0"⟩ (.prim ⟨"clauses", "s1"⟩ .compare (.loc ⟨"clauses", "s2"⟩ 1) (.lit ⟨"clauses", "s3"⟩
  (.nat 0))) ⟨"order", 3⟩ [(1, (.lit ⟨"clauses", "s4"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] (some (.letIn ⟨"clauses", "s5"⟩ (.prim
  ⟨"clauses", "s6"⟩ .sub (.loc ⟨"clauses", "s7"⟩ 1) (.lit ⟨"clauses", "s8"⟩ (.nat 1))) (.letIn ⟨"clauses", "s9"⟩ (.get ⟨"clauses", "s10"⟩
  (.loc ⟨"clauses", "s11"⟩ 1) (.loc ⟨"clauses", "s12"⟩ 0)) (.caseOf ⟨"clauses", "s13"⟩ (.prim ⟨"clauses", "s14"⟩ .compare (.len ⟨"clauses",
  "s15"⟩ (.loc ⟨"clauses", "s16"⟩ 0)) (.lit ⟨"clauses", "s17"⟩ (.nat 2))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"clauses", "s18"⟩ (.prim ⟨"clauses",
  "s19"⟩ .compare (.prim ⟨"clauses", "s20"⟩ .bor (.get ⟨"clauses", "s21"⟩ (.loc ⟨"clauses", "s22"⟩ 1) (.lit ⟨"clauses", "s23"⟩ (.nat 0)))
  (.get ⟨"clauses", "s24"⟩ (.loc ⟨"clauses", "s25"⟩ 1) (.lit ⟨"clauses", "s26"⟩ (.nat 1)))) (.lit ⟨"clauses", "s27"⟩ (.nat 0))) ⟨"order", 3⟩
  [(0, (.lit ⟨"clauses", "s28"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] (some (.call ⟨"clauses", "s29"⟩ 0 [(.loc ⟨"clauses", "s30"⟩ 3), (.loc
  ⟨"clauses", "s31"⟩ 2)]))))] (some (.lit ⟨"clauses", "s32"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))))))))
def def_clauses : Def := ⟨"clauses", 2, .plain body_clauses⟩
def body_follows : Expr := (.letIn ⟨"follows", "s0"⟩ (.get ⟨"follows", "s1"⟩ (.loc ⟨"follows", "s2"⟩ 2) (.loc ⟨"follows", "s3"⟩ 3)) (.caseOf
  ⟨"follows", "s4"⟩ (.prim ⟨"follows", "s5"⟩ .compare (.loc ⟨"follows", "s6"⟩ 0) (.loc ⟨"follows", "s7"⟩ 2)) ⟨"order", 3⟩ [(0, (.letIn
  ⟨"follows", "s8"⟩ (.get ⟨"follows", "s9"⟩ (.loc ⟨"follows", "s10"⟩ 2) (.loc ⟨"follows", "s11"⟩ 1)) (.letIn ⟨"follows", "s12"⟩ (.letIn
  ⟨"follows", "s13"⟩ (.get ⟨"follows", "s14"⟩ (.loc ⟨"follows", "s15"⟩ 0) (.lit ⟨"follows", "s16"⟩ (.nat 0))) (.prim ⟨"follows", "s17"⟩
  .bxor (.loc ⟨"follows", "s18"⟩ 0) (.prim ⟨"follows", "s19"⟩ .band (.loc ⟨"follows", "s20"⟩ 0) (.loc ⟨"follows", "s21"⟩ 8)))) (.letIn
  ⟨"follows", "s22"⟩ (.letIn ⟨"follows", "s23"⟩ (.get ⟨"follows", "s24"⟩ (.loc ⟨"follows", "s25"⟩ 1) (.lit ⟨"follows", "s26"⟩ (.nat 1)))
  (.prim ⟨"follows", "s27"⟩ .bxor (.loc ⟨"follows", "s28"⟩ 0) (.prim ⟨"follows", "s29"⟩ .band (.loc ⟨"follows", "s30"⟩ 0) (.loc ⟨"follows",
  "s31"⟩ 10)))) (.caseOf ⟨"follows", "s32"⟩ (.prim ⟨"follows", "s33"⟩ .compare (.loc ⟨"follows", "s34"⟩ 1) (.lit ⟨"follows", "s35"⟩ (.nat
  0))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"follows", "s36"⟩ (.prim ⟨"follows", "s37"⟩ .compare (.loc ⟨"follows", "s38"⟩ 1) (.lit ⟨"follows", "s39"⟩
  (.nat 0))) ⟨"order", 3⟩ [(1, (.lit ⟨"follows", "s40"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] (some (.caseOf ⟨"follows", "s41"⟩ (.prim
  ⟨"follows", "s42"⟩ .compare (.prim ⟨"follows", "s43"⟩ .band (.loc ⟨"follows", "s44"⟩ 1) (.prim ⟨"follows", "s45"⟩ .sub (.loc ⟨"follows",
  "s46"⟩ 1) (.lit ⟨"follows", "s47"⟩ (.nat 1)))) (.lit ⟨"follows", "s48"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.call ⟨"follows", "s49"⟩ 1 [(.loc
  ⟨"follows", "s50"⟩ 7), (.loc ⟨"follows", "s51"⟩ 8), (.loc ⟨"follows", "s52"⟩ 9), (.prim ⟨"follows", "s53"⟩ .add (.loc ⟨"follows", "s54"⟩
  10) (.lit ⟨"follows", "s55"⟩ (.nat 1))), (.prim ⟨"follows", "s56"⟩ .bor (.loc ⟨"follows", "s57"⟩ 11) (.loc ⟨"follows", "s58"⟩ 2)), (.loc
  ⟨"follows", "s59"⟩ 12)]))] (some (.lit ⟨"follows", "s60"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))))] (some (.caseOf ⟨"follows", "s61"⟩
  (.prim ⟨"follows", "s62"⟩ .compare (.loc ⟨"follows", "s63"⟩ 0) (.lit ⟨"follows", "s64"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"follows",
  "s65"⟩ (.prim ⟨"follows", "s66"⟩ .compare (.prim ⟨"follows", "s67"⟩ .band (.loc ⟨"follows", "s68"⟩ 2) (.prim ⟨"follows", "s69"⟩ .sub (.loc
  ⟨"follows", "s70"⟩ 2) (.lit ⟨"follows", "s71"⟩ (.nat 1)))) (.lit ⟨"follows", "s72"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.call ⟨"follows", "s73"⟩
  1 [(.loc ⟨"follows", "s74"⟩ 7), (.loc ⟨"follows", "s75"⟩ 8), (.loc ⟨"follows", "s76"⟩ 9), (.prim ⟨"follows", "s77"⟩ .add (.loc ⟨"follows",
  "s78"⟩ 10) (.lit ⟨"follows", "s79"⟩ (.nat 1))), (.loc ⟨"follows", "s80"⟩ 11), (.prim ⟨"follows", "s81"⟩ .bor (.loc ⟨"follows", "s82"⟩ 12)
  (.loc ⟨"follows", "s83"⟩ 3))]))] (some (.lit ⟨"follows", "s84"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some (.lit ⟨"follows", "s85"⟩
  (.case ⟨"truth", 2⟩ 0 (.tuple [])))))))))))] (some (.lit ⟨"follows", "s86"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))
def def_follows : Def := ⟨"follows", 6, .plain body_follows⟩
def body_steps : Expr := (.letIn ⟨"steps", "s0"⟩ (.get ⟨"steps", "s1"⟩ (.loc ⟨"steps", "s2"⟩ 0) (.loc ⟨"steps", "s3"⟩ 1)) (.letIn ⟨"steps",
  "s4"⟩ (.get ⟨"steps", "s5"⟩ (.loc ⟨"steps", "s6"⟩ 0) (.lit ⟨"steps", "s7"⟩ (.nat 0))) (.letIn ⟨"steps", "s8"⟩ (.get ⟨"steps", "s9"⟩ (.loc
  ⟨"steps", "s10"⟩ 1) (.lit ⟨"steps", "s11"⟩ (.nat 1))) (.call ⟨"steps", "s12"⟩ 3 [(.call ⟨"steps", "s13"⟩ 1 [(.loc ⟨"steps", "s14"⟩ 3),
  (.loc ⟨"steps", "s15"⟩ 4), (.loc ⟨"steps", "s16"⟩ 2), (.lit ⟨"steps", "s17"⟩ (.nat 2)), (.loc ⟨"steps", "s18"⟩ 1), (.loc ⟨"steps", "s19"⟩
  0)]), (.loc ⟨"steps", "s20"⟩ 3), (.loc ⟨"steps", "s21"⟩ 4), (.prim ⟨"steps", "s22"⟩ .bor (.loc ⟨"steps", "s23"⟩ 1) (.loc ⟨"steps", "s24"⟩
  0))]))))
def def_steps : Def := ⟨"steps", 2, .plain body_steps⟩
def rules_next : List Rule := [⟨[(.con0 ⟨"truth", 2⟩ 1), .var, .var, .var], (.caseOf ⟨"next", "s0"⟩ (.prim ⟨"next", "s1"⟩ .compare (.loc
  ⟨"next", "s2"⟩ 2) (.lit ⟨"next", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.lit ⟨"next", "s4"⟩ (.nat 1)))] (some (.call ⟨"next", "s5"⟩ 2 [(.loc
  ⟨"next", "s6"⟩ 0), (.prim ⟨"next", "s7"⟩ .add (.loc ⟨"next", "s8"⟩ 1) (.lit ⟨"next", "s9"⟩ (.nat 1)))])))⟩, ⟨[.var, .var, .var, .var],
  (.tup ⟨"next", "s10"⟩ [(.loc ⟨"next", "s11"⟩ 2)])⟩]
def def_next : Def := ⟨"next", 4, .ruled rules_next⟩
def rules_begin : List Rule := [⟨[(.con0 ⟨"truth", 2⟩ 1), .var, .var], (.call ⟨"begin", "s0"⟩ 2 [(.loc ⟨"begin", "s1"⟩ 0), (.loc ⟨"begin",
  "s2"⟩ 1)])⟩, ⟨[.var, .var, .var], (.lit ⟨"begin", "s3"⟩ (.nat 0))⟩]
def def_begin : Def := ⟨"begin", 3, .ruled rules_begin⟩
def body_main : Expr := (.caseOf ⟨"main", "s0"⟩ (.prim ⟨"main", "s1"⟩ .compare (.len ⟨"main", "s2"⟩ (.loc ⟨"main", "s3"⟩ 0)) (.lit ⟨"main",
  "s4"⟩ (.nat 2))) ⟨"order", 3⟩ [(1, (.call ⟨"main", "s5"⟩ 4 [(.call ⟨"main", "s6"⟩ 0 [(.get ⟨"main", "s7"⟩ (.loc ⟨"main", "s8"⟩ 1) (.lit
  ⟨"main", "s9"⟩ (.nat 1))), (.get ⟨"main", "s10"⟩ (.loc ⟨"main", "s11"⟩ 1) (.lit ⟨"main", "s12"⟩ (.nat 0)))]), (.get ⟨"main", "s13"⟩ (.loc
  ⟨"main", "s14"⟩ 1) (.lit ⟨"main", "s15"⟩ (.nat 1))), (.get ⟨"main", "s16"⟩ (.loc ⟨"main", "s17"⟩ 1) (.lit ⟨"main", "s18"⟩ (.nat 0)))]))]
  (some (.lit ⟨"main", "s19"⟩ (.nat 0))))
def def_main : Def := ⟨"main", 1, .plain body_main⟩
def program : Program := ⟨[], [def_clauses, def_follows, def_steps, def_next, def_begin, def_main], 5⟩
theorem val_clauses (vs : List Value) : program.value 0 vs = ev program.value vs body_clauses := value_plain (d := def_clauses) rfl rfl
theorem val_follows (vs : List Value) : program.value 1 vs = ev program.value vs body_follows := value_plain (d := def_follows) rfl rfl
theorem val_steps (vs : List Value) : program.value 2 vs = ev program.value vs body_steps := value_plain (d := def_steps) rfl rfl
theorem val_next (vs : List Value) : program.value 3 vs = (firstMatch rules_next vs).bind fun r => ev program.value r.1 r.2 := value_ruled
  (d := def_next) rfl rfl
theorem val_begin (vs : List Value) : program.value 4 vs = (firstMatch rules_begin vs).bind fun r => ev program.value r.1 r.2 := value_ruled
  (d := def_begin) rfl rfl
theorem val_main (vs : List Value) : program.value 5 vs = ev program.value vs body_main := value_plain (d := def_main) rfl rfl
end LoomE4.Refute
