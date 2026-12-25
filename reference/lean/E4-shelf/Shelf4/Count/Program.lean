import Shelf4.Prim
/- Written by a script from the document in data. The audit compares the two. -/
namespace LoomE4.CountGenerated

def body_count : Expr :=
  (.caseOf ⟨"count", "s0"⟩ (.prim ⟨"count", "s1"⟩ .compare (.loc ⟨"count", "s2"⟩ 0) (.lit ⟨"count", "s3"⟩ (.nat 2))) ⟨"order", 3⟩ [(2, (.call ⟨"count", "s4"⟩ 4 [(.call ⟨"count", "s5"⟩ 1 [(.lit ⟨"count", "s6"⟩ (.nat 2)), (.loc ⟨"count", "s7"⟩ 1), (.prim ⟨"count", "s8"⟩ .sub (.prim ⟨"count", "s9"⟩ .shl (.lit ⟨"count", "s10"⟩ (.nat 1)) (.loc ⟨"count", "s11"⟩ 1)) (.lit ⟨"count", "s12"⟩ (.nat 4)))]), (.lit ⟨"count", "s13"⟩ (.nat 1)), (.loc ⟨"count", "s14"⟩ 1)]))] (some (.lit ⟨"count", "s15"⟩ (.nat 0))))
def def_count : Def := ⟨"count", 1, .plain body_count⟩

def body_sieve : Expr :=
  (.letIn ⟨"sieve", "s0"⟩ (.prim ⟨"sieve", "s1"⟩ .mul (.loc ⟨"sieve", "s2"⟩ 0) (.loc ⟨"sieve", "s3"⟩ 0)) (.caseOf ⟨"sieve", "s4"⟩ (.prim ⟨"sieve", "s5"⟩ .compare (.loc ⟨"sieve", "s6"⟩ 0) (.loc ⟨"sieve", "s7"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"sieve", "s8"⟩ 1 [(.prim ⟨"sieve", "s9"⟩ .add (.loc ⟨"sieve", "s10"⟩ 2) (.lit ⟨"sieve", "s11"⟩ (.nat 1))), (.loc ⟨"sieve", "s12"⟩ 3), (.caseOf ⟨"sieve", "s13"⟩ (.prim ⟨"sieve", "s14"⟩ .compare (.prim ⟨"sieve", "s15"⟩ .band (.loc ⟨"sieve", "s16"⟩ 4) (.prim ⟨"sieve", "s17"⟩ .shl (.lit ⟨"sieve", "s18"⟩ (.nat 1)) (.loc ⟨"sieve", "s19"⟩ 2))) (.lit ⟨"sieve", "s20"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.loc ⟨"sieve", "s21"⟩ 5))] (some (.call ⟨"sieve", "s22"⟩ 2 [(.loc ⟨"sieve", "s23"⟩ 2), (.loc ⟨"sieve", "s24"⟩ 1), (.loc ⟨"sieve", "s25"⟩ 3), (.loc ⟨"sieve", "s26"⟩ 4)])))]))] (some (.loc ⟨"sieve", "s27"⟩ 3))))
def def_sieve : Def := ⟨"sieve", 3, .plain body_sieve⟩

def body_strike : Expr :=
  (.prim ⟨"strike", "s0"⟩ .bxor (.loc ⟨"strike", "s1"⟩ 3) (.prim ⟨"strike", "s2"⟩ .band (.loc ⟨"strike", "s3"⟩ 3) (.prim ⟨"strike", "s4"⟩ .shl (.call ⟨"strike", "s5"⟩ 3 [(.lit ⟨"strike", "s6"⟩ (.nat 1)), (.loc ⟨"strike", "s7"⟩ 0), (.prim ⟨"strike", "s8"⟩ .sub (.loc ⟨"strike", "s9"⟩ 2) (.loc ⟨"strike", "s10"⟩ 1))]) (.loc ⟨"strike", "s11"⟩ 1))))
def def_strike : Def := ⟨"strike", 4, .plain body_strike⟩

def body_repeat : Expr :=
  (.caseOf ⟨"repeat", "s0"⟩ (.prim ⟨"repeat", "s1"⟩ .compare (.loc ⟨"repeat", "s2"⟩ 1) (.loc ⟨"repeat", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"repeat", "s4"⟩ 3 [(.prim ⟨"repeat", "s5"⟩ .bor (.loc ⟨"repeat", "s6"⟩ 1) (.prim ⟨"repeat", "s7"⟩ .shl (.loc ⟨"repeat", "s8"⟩ 1) (.loc ⟨"repeat", "s9"⟩ 2))), (.prim ⟨"repeat", "s10"⟩ .add (.loc ⟨"repeat", "s11"⟩ 2) (.loc ⟨"repeat", "s12"⟩ 2)), (.loc ⟨"repeat", "s13"⟩ 3)]))] (some (.loc ⟨"repeat", "s14"⟩ 0)))
def def_repeat : Def := ⟨"repeat", 3, .plain body_repeat⟩

def body_fold : Expr :=
  (.caseOf ⟨"fold", "s0"⟩ (.prim ⟨"fold", "s1"⟩ .compare (.loc ⟨"fold", "s2"⟩ 1) (.loc ⟨"fold", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.letIn ⟨"fold", "s4"⟩ (.call ⟨"fold", "s5"⟩ 3 [(.prim ⟨"fold", "s6"⟩ .sub (.prim ⟨"fold", "s7"⟩ .shl (.lit ⟨"fold", "s8"⟩ (.nat 1)) (.loc ⟨"fold", "s9"⟩ 2)) (.lit ⟨"fold", "s10"⟩ (.nat 1))), (.prim ⟨"fold", "s11"⟩ .add (.loc ⟨"fold", "s12"⟩ 2) (.loc ⟨"fold", "s13"⟩ 2)), (.loc ⟨"fold", "s14"⟩ 3)]) (.call ⟨"fold", "s15"⟩ 4 [(.prim ⟨"fold", "s16"⟩ .add (.prim ⟨"fold", "s17"⟩ .band (.loc ⟨"fold", "s18"⟩ 2) (.loc ⟨"fold", "s19"⟩ 0)) (.prim ⟨"fold", "s20"⟩ .band (.prim ⟨"fold", "s21"⟩ .shr (.loc ⟨"fold", "s22"⟩ 2) (.loc ⟨"fold", "s23"⟩ 3)) (.loc ⟨"fold", "s24"⟩ 0))), (.prim ⟨"fold", "s25"⟩ .add (.loc ⟨"fold", "s26"⟩ 3) (.loc ⟨"fold", "s27"⟩ 3)), (.loc ⟨"fold", "s28"⟩ 4)])))] (some (.loc ⟨"fold", "s29"⟩ 0)))
def def_fold : Def := ⟨"fold", 3, .plain body_fold⟩

def program : Program := ⟨[], [def_count, def_sieve, def_strike, def_repeat, def_fold], 0⟩

theorem value_count (vs : List Value) : program.value 0 vs = ev program.value vs body_count :=
  value_plain (d := def_count) rfl rfl
theorem value_sieve (vs : List Value) : program.value 1 vs = ev program.value vs body_sieve :=
  value_plain (d := def_sieve) rfl rfl
theorem value_strike (vs : List Value) : program.value 2 vs = ev program.value vs body_strike :=
  value_plain (d := def_strike) rfl rfl
theorem value_repeat (vs : List Value) : program.value 3 vs = ev program.value vs body_repeat :=
  value_plain (d := def_repeat) rfl rfl
theorem value_fold (vs : List Value) : program.value 4 vs = ev program.value vs body_fold :=
  value_plain (d := def_fold) rfl rfl

end LoomE4.CountGenerated
