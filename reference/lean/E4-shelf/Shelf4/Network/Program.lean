import Shelf4.Meaning
/-
The program of `examples/18-sorting-network`, as the audit compares it with that file. Definitions are numbered by place, and a
variable by its distance to the innermost binder. What each one returns, for a network of n wires, with N = 2^n:

 0 eqResult  1 if an order is "equal", else 0          9 step    one comparator: and, or of two columns
 1 ltResult  1 if an order is "less", else 0          10 valid   1 if all comparators from the k-th on are (i, j) with i < j < n
 2 eq        1 if two numbers are equal, else 0       11 apply   all comparators from the k-th on
 3 lt        1 if one is less than the other, else 0  12 bad     the mask of the inputs with a wrong neighbour pair
 4 repeat    a pattern of digits, repeated up to N    13 find    the place of a digit 1
 5 column    the N values of one wire as one number   14 answer  yes, or no with a place of the mask
 6 build     the columns of all wires                 15 run     the whole calculation for a valid network
 7 at        the i-th column                          16 check   the entry: looks at the shape, then valid, then run
 8 put       the columns with the i-th one replaced
-/
namespace LoomE4.Network

def rules_eqResult : List Rule := [⟨[(.con0 ⟨"order", 3⟩ 1)], (.lit ⟨"eqResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"eqResult",
  "no"⟩ (.nat 0))⟩]
def def_eqResult : Def := ⟨"eqResult", 1, .ruled rules_eqResult⟩
def rules_ltResult : List Rule := [⟨[(.con0 ⟨"order", 3⟩ 0)], (.lit ⟨"ltResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"ltResult",
  "no"⟩ (.nat 0))⟩]
def def_ltResult : Def := ⟨"ltResult", 1, .ruled rules_ltResult⟩
def body_eq : Expr := (.call ⟨"eq", "s0"⟩ 0 [(.prim ⟨"eq", "s1"⟩ .compare (.loc ⟨"eq", "s2"⟩ 0) (.loc ⟨"eq", "s3"⟩ 1))])
def def_eq : Def := ⟨"eq", 2, .plain body_eq⟩
def body_lt : Expr := (.call ⟨"lt", "s0"⟩ 1 [(.prim ⟨"lt", "s1"⟩ .compare (.loc ⟨"lt", "s2"⟩ 0) (.loc ⟨"lt", "s3"⟩ 1))])
def def_lt : Def := ⟨"lt", 2, .plain body_lt⟩
def body_repeat : Expr := (.caseOf ⟨"repeat", "s0"⟩ (.prim ⟨"repeat", "s1"⟩ .compare (.call ⟨"repeat", "s2"⟩ 3 [(.loc ⟨"repeat",
  "s3"⟩ 1), (.loc ⟨"repeat", "s4"⟩ 2)]) (.lit ⟨"repeat", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"repeat", "s6"⟩ 4 [(.prim
  ⟨"repeat", "s7"⟩ .bor (.loc ⟨"repeat", "s8"⟩ 1) (.prim ⟨"repeat", "s9"⟩ .shl (.loc ⟨"repeat", "s10"⟩ 1) (.loc ⟨"repeat",
  "s11"⟩ 2))), (.prim ⟨"repeat", "s12"⟩ .add (.loc ⟨"repeat", "s13"⟩ 2) (.loc ⟨"repeat", "s14"⟩ 2)), (.loc ⟨"repeat", "s15"⟩
  3)]))] (some (.loc ⟨"repeat", "s16"⟩ 0)))
def def_repeat : Def := ⟨"repeat", 3, .plain body_repeat⟩
def body_column : Expr := (.call ⟨"column", "s0"⟩ 4 [(.prim ⟨"column", "s1"⟩ .shl (.prim ⟨"column", "s2"⟩ .sub (.prim ⟨"column",
  "s3"⟩ .shl (.lit ⟨"column", "s4"⟩ (.nat 1)) (.loc ⟨"column", "s5"⟩ 0)) (.lit ⟨"column", "s6"⟩ (.nat 1))) (.loc ⟨"column",
  "s7"⟩ 0)), (.prim ⟨"column", "s8"⟩ .add (.loc ⟨"column", "s9"⟩ 0) (.loc ⟨"column", "s10"⟩ 0)), (.loc ⟨"column", "s11"⟩ 1)])
def def_column : Def := ⟨"column", 2, .plain body_column⟩
def body_build : Expr := (.caseOf ⟨"build", "s0"⟩ (.prim ⟨"build", "s1"⟩ .compare (.call ⟨"build", "s2"⟩ 2 [(.loc ⟨"build",
  "s3"⟩ 0), (.lit ⟨"build", "s4"⟩ (.nat 0))]) (.lit ⟨"build", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.loc ⟨"build", "s6"⟩ 3))]
  (some (.letIn ⟨"build", "s7"⟩ (.prim ⟨"build", "s8"⟩ .sub (.loc ⟨"build", "s9"⟩ 0) (.lit ⟨"build", "s10"⟩ (.nat 1))) (.call
  ⟨"build", "s11"⟩ 6 [(.loc ⟨"build", "s12"⟩ 0), (.loc ⟨"build", "s13"⟩ 2), (.tup ⟨"build", "s14"⟩ [(.call ⟨"build", "s15"⟩ 5
  [(.prim ⟨"build", "s16"⟩ .shl (.lit ⟨"build", "s17"⟩ (.nat 1)) (.loc ⟨"build", "s18"⟩ 0)), (.loc ⟨"build", "s19"⟩ 2)]), (.loc
  ⟨"build", "s20"⟩ 3)])]))))
def def_build : Def := ⟨"build", 3, .plain body_build⟩
def body_at : Expr := (.caseOf ⟨"at", "s0"⟩ (.prim ⟨"at", "s1"⟩ .compare (.call ⟨"at", "s2"⟩ 2 [(.loc ⟨"at", "s3"⟩ 1), (.lit
  ⟨"at", "s4"⟩ (.nat 0))]) (.lit ⟨"at", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.get ⟨"at", "s6"⟩ (.loc ⟨"at", "s7"⟩ 1) (.lit ⟨"at",
  "s8"⟩ (.nat 0))))] (some (.call ⟨"at", "s9"⟩ 7 [(.get ⟨"at", "s10"⟩ (.loc ⟨"at", "s11"⟩ 0) (.lit ⟨"at", "s12"⟩ (.nat 1))),
  (.prim ⟨"at", "s13"⟩ .sub (.loc ⟨"at", "s14"⟩ 1) (.lit ⟨"at", "s15"⟩ (.nat 1)))])))
def def_at : Def := ⟨"at", 2, .plain body_at⟩
def body_put : Expr := (.caseOf ⟨"put", "s0"⟩ (.prim ⟨"put", "s1"⟩ .compare (.call ⟨"put", "s2"⟩ 2 [(.loc ⟨"put", "s3"⟩ 1),
  (.lit ⟨"put", "s4"⟩ (.nat 0))]) (.lit ⟨"put", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.tup ⟨"put", "s6"⟩ [(.loc ⟨"put", "s7"⟩ 3),
  (.get ⟨"put", "s8"⟩ (.loc ⟨"put", "s9"⟩ 1) (.lit ⟨"put", "s10"⟩ (.nat 1)))]))] (some (.tup ⟨"put", "s11"⟩ [(.get ⟨"put",
  "s12"⟩ (.loc ⟨"put", "s13"⟩ 0) (.lit ⟨"put", "s14"⟩ (.nat 0))), (.call ⟨"put", "s15"⟩ 8 [(.get ⟨"put", "s16"⟩ (.loc ⟨"put",
  "s17"⟩ 0) (.lit ⟨"put", "s18"⟩ (.nat 1))), (.prim ⟨"put", "s19"⟩ .sub (.loc ⟨"put", "s20"⟩ 1) (.lit ⟨"put", "s21"⟩ (.nat 1))),
  (.loc ⟨"put", "s22"⟩ 2)])])))
def def_put : Def := ⟨"put", 3, .plain body_put⟩
def body_step : Expr := (.letIn ⟨"step", "s0"⟩ (.call ⟨"step", "s1"⟩ 7 [(.loc ⟨"step", "s2"⟩ 0), (.loc ⟨"step", "s3"⟩ 1)])
  (.letIn ⟨"step", "s4"⟩ (.call ⟨"step", "s5"⟩ 7 [(.loc ⟨"step", "s6"⟩ 1), (.loc ⟨"step", "s7"⟩ 3)]) (.call ⟨"step", "s8"⟩ 8
  [(.call ⟨"step", "s9"⟩ 8 [(.loc ⟨"step", "s10"⟩ 2), (.loc ⟨"step", "s11"⟩ 3), (.prim ⟨"step", "s12"⟩ .band (.loc ⟨"step",
  "s13"⟩ 1) (.loc ⟨"step", "s14"⟩ 0))]), (.loc ⟨"step", "s15"⟩ 4), (.prim ⟨"step", "s16"⟩ .bor (.loc ⟨"step", "s17"⟩ 1) (.loc
  ⟨"step", "s18"⟩ 0))])))
def def_step : Def := ⟨"step", 3, .plain body_step⟩
def body_valid : Expr := (.caseOf ⟨"valid", "s0"⟩ (.prim ⟨"valid", "s1"⟩ .compare (.call ⟨"valid", "s2"⟩ 2 [(.loc ⟨"valid",
  "s3"⟩ 3), (.loc ⟨"valid", "s4"⟩ 2)]) (.lit ⟨"valid", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.lit ⟨"valid", "s6"⟩ (.nat 1)))]
  (some (.letIn ⟨"valid", "s7"⟩ (.get ⟨"valid", "s8"⟩ (.loc ⟨"valid", "s9"⟩ 1) (.loc ⟨"valid", "s10"⟩ 3)) (.caseOf ⟨"valid",
  "s11"⟩ (.prim ⟨"valid", "s12"⟩ .compare (.call ⟨"valid", "s13"⟩ 2 [(.len ⟨"valid", "s14"⟩ (.loc ⟨"valid", "s15"⟩ 0)), (.lit
  ⟨"valid", "s16"⟩ (.nat 2))]) (.lit ⟨"valid", "s17"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.letIn ⟨"valid", "s18"⟩ (.get ⟨"valid",
  "s19"⟩ (.loc ⟨"valid", "s20"⟩ 1) (.lit ⟨"valid", "s21"⟩ (.nat 0))) (.letIn ⟨"valid", "s22"⟩ (.get ⟨"valid", "s23"⟩ (.loc
  ⟨"valid", "s24"⟩ 2) (.lit ⟨"valid", "s25"⟩ (.nat 1))) (.caseOf ⟨"valid", "s26"⟩ (.prim ⟨"valid", "s27"⟩ .compare (.call
  ⟨"valid", "s28"⟩ 3 [(.loc ⟨"valid", "s29"⟩ 1), (.loc ⟨"valid", "s30"⟩ 0)]) (.lit ⟨"valid", "s31"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,
  (.caseOf ⟨"valid", "s32"⟩ (.prim ⟨"valid", "s33"⟩ .compare (.call ⟨"valid", "s34"⟩ 3 [(.loc ⟨"valid", "s35"⟩ 1), (.loc
  ⟨"valid", "s36"⟩ 5)]) (.lit ⟨"valid", "s37"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"valid", "s38"⟩ 10 [(.loc ⟨"valid", "s39"⟩
  6), (.loc ⟨"valid", "s40"⟩ 7), (.loc ⟨"valid", "s41"⟩ 8), (.prim ⟨"valid", "s42"⟩ .add (.loc ⟨"valid", "s43"⟩ 9) (.lit
  ⟨"valid", "s44"⟩ (.nat 1)))]))] (some (.lit ⟨"valid", "s45"⟩ (.nat 0)))))] (some (.lit ⟨"valid", "s46"⟩ (.nat 0)))))))] (some
  (.lit ⟨"valid", "s47"⟩ (.nat 0)))))))
def def_valid : Def := ⟨"valid", 4, .plain body_valid⟩
def body_apply : Expr := (.caseOf ⟨"apply", "s0"⟩ (.prim ⟨"apply", "s1"⟩ .compare (.call ⟨"apply", "s2"⟩ 2 [(.loc ⟨"apply",
  "s3"⟩ 3), (.loc ⟨"apply", "s4"⟩ 2)]) (.lit ⟨"apply", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.loc ⟨"apply", "s6"⟩ 1))] (some
  (.letIn ⟨"apply", "s7"⟩ (.get ⟨"apply", "s8"⟩ (.loc ⟨"apply", "s9"⟩ 1) (.loc ⟨"apply", "s10"⟩ 3)) (.call ⟨"apply", "s11"⟩ 11
  [(.call ⟨"apply", "s12"⟩ 9 [(.loc ⟨"apply", "s13"⟩ 1), (.get ⟨"apply", "s14"⟩ (.loc ⟨"apply", "s15"⟩ 0) (.lit ⟨"apply", "s16"⟩
  (.nat 0))), (.get ⟨"apply", "s17"⟩ (.loc ⟨"apply", "s18"⟩ 0) (.lit ⟨"apply", "s19"⟩ (.nat 1)))]), (.loc ⟨"apply", "s20"⟩ 2),
  (.loc ⟨"apply", "s21"⟩ 3), (.prim ⟨"apply", "s22"⟩ .add (.loc ⟨"apply", "s23"⟩ 4) (.lit ⟨"apply", "s24"⟩ (.nat 1)))]))))
def def_apply : Def := ⟨"apply", 4, .plain body_apply⟩
def body_bad : Expr := (.caseOf ⟨"bad", "s0"⟩ (.prim ⟨"bad", "s1"⟩ .compare (.call ⟨"bad", "s2"⟩ 3 [(.loc ⟨"bad", "s3"⟩ 1),
  (.lit ⟨"bad", "s4"⟩ (.nat 2))]) (.lit ⟨"bad", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.loc ⟨"bad", "s6"⟩ 4))] (some (.letIn
  ⟨"bad", "s7"⟩ (.get ⟨"bad", "s8"⟩ (.loc ⟨"bad", "s9"⟩ 0) (.lit ⟨"bad", "s10"⟩ (.nat 0))) (.letIn ⟨"bad", "s11"⟩ (.get ⟨"bad",
  "s12"⟩ (.get ⟨"bad", "s13"⟩ (.loc ⟨"bad", "s14"⟩ 1) (.lit ⟨"bad", "s15"⟩ (.nat 1))) (.lit ⟨"bad", "s16"⟩ (.nat 0))) (.call
  ⟨"bad", "s17"⟩ 12 [(.get ⟨"bad", "s18"⟩ (.loc ⟨"bad", "s19"⟩ 2) (.lit ⟨"bad", "s20"⟩ (.nat 1))), (.prim ⟨"bad", "s21"⟩ .sub
  (.loc ⟨"bad", "s22"⟩ 3) (.lit ⟨"bad", "s23"⟩ (.nat 1))), (.loc ⟨"bad", "s24"⟩ 4), (.prim ⟨"bad", "s25"⟩ .bor (.loc ⟨"bad",
  "s26"⟩ 5) (.prim ⟨"bad", "s27"⟩ .band (.loc ⟨"bad", "s28"⟩ 1) (.prim ⟨"bad", "s29"⟩ .bxor (.loc ⟨"bad", "s30"⟩ 4) (.loc
  ⟨"bad", "s31"⟩ 0))))])))))
def def_bad : Def := ⟨"bad", 4, .plain body_bad⟩
def body_find : Expr := (.caseOf ⟨"find", "s0"⟩ (.prim ⟨"find", "s1"⟩ .compare (.call ⟨"find", "s2"⟩ 2 [(.loc ⟨"find", "s3"⟩ 1),
  (.lit ⟨"find", "s4"⟩ (.nat 1))]) (.lit ⟨"find", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.loc ⟨"find", "s6"⟩ 3))] (some (.letIn
  ⟨"find", "s7"⟩ (.prim ⟨"find", "s8"⟩ .shr (.loc ⟨"find", "s9"⟩ 1) (.lit ⟨"find", "s10"⟩ (.nat 1))) (.letIn ⟨"find", "s11"⟩
  (.prim ⟨"find", "s12"⟩ .band (.loc ⟨"find", "s13"⟩ 1) (.prim ⟨"find", "s14"⟩ .sub (.prim ⟨"find", "s15"⟩ .shl (.lit ⟨"find",
  "s16"⟩ (.nat 1)) (.loc ⟨"find", "s17"⟩ 0)) (.lit ⟨"find", "s18"⟩ (.nat 1)))) (.caseOf ⟨"find", "s19"⟩ (.prim ⟨"find", "s20"⟩
  .compare (.call ⟨"find", "s21"⟩ 2 [(.loc ⟨"find", "s22"⟩ 0), (.lit ⟨"find", "s23"⟩ (.nat 0))]) (.lit ⟨"find", "s24"⟩ (.nat
  1))) ⟨"order", 3⟩ [(1, (.call ⟨"find", "s25"⟩ 13 [(.prim ⟨"find", "s26"⟩ .shr (.loc ⟨"find", "s27"⟩ 3) (.loc ⟨"find", "s28"⟩
  2)), (.loc ⟨"find", "s29"⟩ 2), (.prim ⟨"find", "s30"⟩ .add (.loc ⟨"find", "s31"⟩ 5) (.loc ⟨"find", "s32"⟩ 2))]))] (some (.call
  ⟨"find", "s33"⟩ 13 [(.loc ⟨"find", "s34"⟩ 0), (.loc ⟨"find", "s35"⟩ 1), (.loc ⟨"find", "s36"⟩ 4)])))))))
def def_find : Def := ⟨"find", 3, .plain body_find⟩
def body_answer : Expr := (.caseOf ⟨"answer", "s0"⟩ (.prim ⟨"answer", "s1"⟩ .compare (.call ⟨"answer", "s2"⟩ 2 [(.loc ⟨"answer",
  "s3"⟩ 0), (.lit ⟨"answer", "s4"⟩ (.nat 0))]) (.lit ⟨"answer", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.cas ⟨"answer", "s6"⟩
  ⟨"sorting", 2⟩ 0 (.lit ⟨"answer", "s7"⟩ (.tuple []))))] (some (.cas ⟨"answer", "s8"⟩ ⟨"sorting", 2⟩ 1 (.call ⟨"answer", "s9"⟩
  13 [(.loc ⟨"answer", "s10"⟩ 0), (.loc ⟨"answer", "s11"⟩ 1), (.lit ⟨"answer", "s12"⟩ (.nat 0))]))))
def def_answer : Def := ⟨"answer", 2, .plain body_answer⟩
def body_run : Expr := (.letIn ⟨"run", "s0"⟩ (.prim ⟨"run", "s1"⟩ .shl (.lit ⟨"run", "s2"⟩ (.nat 1)) (.loc ⟨"run", "s3"⟩ 0))
  (.letIn ⟨"run", "s4"⟩ (.call ⟨"run", "s5"⟩ 11 [(.call ⟨"run", "s6"⟩ 6 [(.loc ⟨"run", "s7"⟩ 1), (.loc ⟨"run", "s8"⟩ 0), (.lit
  ⟨"run", "s9"⟩ (.tuple []))]), (.loc ⟨"run", "s10"⟩ 2), (.loc ⟨"run", "s11"⟩ 3), (.lit ⟨"run", "s12"⟩ (.nat 0))]) (.call
  ⟨"run", "s13"⟩ 14 [(.call ⟨"run", "s14"⟩ 12 [(.loc ⟨"run", "s15"⟩ 0), (.loc ⟨"run", "s16"⟩ 2), (.prim ⟨"run", "s17"⟩ .sub
  (.prim ⟨"run", "s18"⟩ .shl (.lit ⟨"run", "s19"⟩ (.nat 1)) (.loc ⟨"run", "s20"⟩ 1)) (.lit ⟨"run", "s21"⟩ (.nat 1))), (.lit
  ⟨"run", "s22"⟩ (.nat 0))]), (.loc ⟨"run", "s23"⟩ 1)])))
def def_run : Def := ⟨"run", 3, .plain body_run⟩
def body_check : Expr := (.caseOf ⟨"check", "s0"⟩ (.prim ⟨"check", "s1"⟩ .compare (.call ⟨"check", "s2"⟩ 2 [(.len ⟨"check",
  "s3"⟩ (.loc ⟨"check", "s4"⟩ 0)), (.lit ⟨"check", "s5"⟩ (.nat 2))]) (.lit ⟨"check", "s6"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.letIn
  ⟨"check", "s7"⟩ (.get ⟨"check", "s8"⟩ (.loc ⟨"check", "s9"⟩ 1) (.lit ⟨"check", "s10"⟩ (.nat 0))) (.letIn ⟨"check", "s11"⟩
  (.get ⟨"check", "s12"⟩ (.loc ⟨"check", "s13"⟩ 2) (.lit ⟨"check", "s14"⟩ (.nat 1))) (.letIn ⟨"check", "s15"⟩ (.len ⟨"check",
  "s16"⟩ (.loc ⟨"check", "s17"⟩ 0)) (.caseOf ⟨"check", "s18"⟩ (.prim ⟨"check", "s19"⟩ .compare (.call ⟨"check", "s20"⟩ 2 [(.loc
  ⟨"check", "s21"⟩ 2), (.loc ⟨"check", "s22"⟩ 2)]) (.lit ⟨"check", "s23"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"check", "s24"⟩
  (.prim ⟨"check", "s25"⟩ .compare (.call ⟨"check", "s26"⟩ 2 [(.loc ⟨"check", "s27"⟩ 1), (.loc ⟨"check", "s28"⟩ 1)]) (.lit
  ⟨"check", "s29"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"check", "s30"⟩ (.prim ⟨"check", "s31"⟩ .compare (.call ⟨"check",
  "s32"⟩ 10 [(.loc ⟨"check", "s33"⟩ 4), (.loc ⟨"check", "s34"⟩ 3), (.loc ⟨"check", "s35"⟩ 2), (.lit ⟨"check", "s36"⟩ (.nat 0))])
  (.lit ⟨"check", "s37"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"check", "s38"⟩ 15 [(.loc ⟨"check", "s39"⟩ 5), (.loc ⟨"check",
  "s40"⟩ 4), (.loc ⟨"check", "s41"⟩ 3)]))] (some (.lit ⟨"check", "s42"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some (.lit
  ⟨"check", "s43"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some (.lit ⟨"check", "s44"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple
  [])))))))))] (some (.lit ⟨"check", "s45"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))))
def def_check : Def := ⟨"check", 1, .plain body_check⟩

def program : Program :=
  ⟨[⟨"sorting", 2⟩], [def_eqResult, def_ltResult, def_eq, def_lt, def_repeat, def_column, def_build, def_at, def_put, def_step,
  def_valid, def_apply, def_bad, def_find, def_answer, def_run, def_check], 16⟩

theorem val_eqResult (vs : List Value) : program.value 0 vs = (firstMatch rules_eqResult vs).bind fun r => ev (program.value) r.1 r.2 :=
  value_ruled (d := def_eqResult) rfl rfl
theorem val_ltResult (vs : List Value) : program.value 1 vs = (firstMatch rules_ltResult vs).bind fun r => ev (program.value) r.1 r.2 :=
  value_ruled (d := def_ltResult) rfl rfl
theorem val_eq (vs : List Value) : program.value 2 vs = ev (program.value) vs body_eq := value_plain (d := def_eq) rfl rfl
theorem val_lt (vs : List Value) : program.value 3 vs = ev (program.value) vs body_lt := value_plain (d := def_lt) rfl rfl
theorem val_repeat (vs : List Value) : program.value 4 vs = ev (program.value) vs body_repeat :=
  value_plain (d := def_repeat) rfl rfl
theorem val_column (vs : List Value) : program.value 5 vs = ev (program.value) vs body_column :=
  value_plain (d := def_column) rfl rfl
theorem val_build (vs : List Value) : program.value 6 vs = ev (program.value) vs body_build :=
  value_plain (d := def_build) rfl rfl
theorem val_at (vs : List Value) : program.value 7 vs = ev (program.value) vs body_at := value_plain (d := def_at) rfl rfl
theorem val_put (vs : List Value) : program.value 8 vs = ev (program.value) vs body_put := value_plain (d := def_put) rfl rfl
theorem val_step (vs : List Value) : program.value 9 vs = ev (program.value) vs body_step :=
  value_plain (d := def_step) rfl rfl
theorem val_valid (vs : List Value) : program.value 10 vs = ev (program.value) vs body_valid :=
  value_plain (d := def_valid) rfl rfl
theorem val_apply (vs : List Value) : program.value 11 vs = ev (program.value) vs body_apply :=
  value_plain (d := def_apply) rfl rfl
theorem val_bad (vs : List Value) : program.value 12 vs = ev (program.value) vs body_bad := value_plain (d := def_bad) rfl rfl
theorem val_find (vs : List Value) : program.value 13 vs = ev (program.value) vs body_find :=
  value_plain (d := def_find) rfl rfl
theorem val_answer (vs : List Value) : program.value 14 vs = ev (program.value) vs body_answer :=
  value_plain (d := def_answer) rfl rfl
theorem val_run (vs : List Value) : program.value 15 vs = ev (program.value) vs body_run := value_plain (d := def_run) rfl rfl
theorem val_check (vs : List Value) : program.value 16 vs = ev (program.value) vs body_check :=
  value_plain (d := def_check) rfl rfl

end LoomE4.Network
