import Shelf4.Meaning

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace ProthGenerated

-- 6d756c (UTF-8 hex)

def «body_mul» : Expr :=
  (.prim ⟨"mul", "n0"⟩ .mul (.loc ⟨"mul", "n1"⟩ 0) (.loc ⟨"mul", "n2"⟩ 1))

def «definition_mul» : Def := ⟨"mul", 2, .plain «body_mul»⟩

-- 6d6d756c (UTF-8 hex)

def «body_mmul» : Expr :=
  (.get ⟨"mmul", "n0"⟩ (.prim ⟨"mmul", "n1"⟩ .divmod (.prim ⟨"mmul", "n2"⟩ .mul (.loc ⟨"mmul", "n3"⟩ 0) (.loc ⟨"mmul", "n4"⟩ 1)) (.loc ⟨"mmul", "n5"⟩ 2)) (.lit ⟨"mmul", "n6"⟩ (.nat 1)))

def «definition_mmul» : Def := ⟨"mmul", 3, .plain «body_mmul»⟩

-- 706f77 (UTF-8 hex)

def «body_pow» : Expr :=
  (.call ⟨"pow", "n0"⟩ 3 [(.loc ⟨"pow", "n1"⟩ 0), (.loc ⟨"pow", "n2"⟩ 1), (.loc ⟨"pow", "n3"⟩ 2), (.lit ⟨"pow", "n4"⟩ (.nat 1))])

def «definition_pow» : Def := ⟨"pow", 3, .plain «body_pow»⟩

-- 706f7762696e (UTF-8 hex)

def «body_powbin» : Expr :=
  (.caseOf ⟨"powbin", "n0"⟩ (.prim ⟨"powbin", "n1"⟩ .compare (.loc ⟨"powbin", "n2"⟩ 1) (.lit ⟨"powbin", "n3"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.loc ⟨"powbin", "n4"⟩ 4)), (1, (.loc ⟨"powbin", "n5"⟩ 4)), (2, (.caseOf ⟨"powbin", "n6"⟩ (.prim ⟨"powbin", "n7"⟩ .compare (.loc ⟨"powbin", "n8"⟩ 2) (.lit ⟨"powbin", "n9"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.letIn ⟨"powbin", "n10"⟩ (.prim ⟨"powbin", "n11"⟩ .shr (.loc ⟨"powbin", "n12"⟩ 3) (.lit ⟨"powbin", "n13"⟩ (.nat 1))) (.caseOf ⟨"powbin", "n14"⟩ (.prim ⟨"powbin", "n15"⟩ .compare (.prim ⟨"powbin", "n16"⟩ .band (.loc ⟨"powbin", "n17"⟩ 4) (.lit ⟨"powbin", "n18"⟩ (.nat 1))) (.lit ⟨"powbin", "n19"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.call ⟨"powbin", "n20"⟩ 3 [(.call ⟨"powbin", "n21"⟩ 1 [(.loc ⟨"powbin", "n22"⟩ 4), (.loc ⟨"powbin", "n23"⟩ 4), (.loc ⟨"powbin", "n24"⟩ 6)]), (.loc ⟨"powbin", "n25"⟩ 1), (.loc ⟨"powbin", "n26"⟩ 6), (.loc ⟨"powbin", "n27"⟩ 7)])), (1, (.call ⟨"powbin", "n28"⟩ 3 [(.call ⟨"powbin", "n29"⟩ 1 [(.loc ⟨"powbin", "n30"⟩ 4), (.loc ⟨"powbin", "n31"⟩ 4), (.loc ⟨"powbin", "n32"⟩ 6)]), (.loc ⟨"powbin", "n33"⟩ 1), (.loc ⟨"powbin", "n34"⟩ 6), (.loc ⟨"powbin", "n35"⟩ 7)])), (2, (.call ⟨"powbin", "n36"⟩ 3 [(.call ⟨"powbin", "n37"⟩ 1 [(.loc ⟨"powbin", "n38"⟩ 4), (.loc ⟨"powbin", "n39"⟩ 4), (.loc ⟨"powbin", "n40"⟩ 6)]), (.loc ⟨"powbin", "n41"⟩ 1), (.loc ⟨"powbin", "n42"⟩ 6), (.call ⟨"powbin", "n43"⟩ 1 [(.loc ⟨"powbin", "n44"⟩ 7), (.loc ⟨"powbin", "n45"⟩ 4), (.loc ⟨"powbin", "n46"⟩ 6)])]))] none))), (1, (.call ⟨"powbin", "n47"⟩ 1 [(.loc ⟨"powbin", "n48"⟩ 5), (.loc ⟨"powbin", "n49"⟩ 2), (.loc ⟨"powbin", "n50"⟩ 4)])), (2, (.letIn ⟨"powbin", "n51"⟩ (.prim ⟨"powbin", "n52"⟩ .shr (.loc ⟨"powbin", "n53"⟩ 3) (.lit ⟨"powbin", "n54"⟩ (.nat 1))) (.caseOf ⟨"powbin", "n55"⟩ (.prim ⟨"powbin", "n56"⟩ .compare (.prim ⟨"powbin", "n57"⟩ .band (.loc ⟨"powbin", "n58"⟩ 4) (.lit ⟨"powbin", "n59"⟩ (.nat 1))) (.lit ⟨"powbin", "n60"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.call ⟨"powbin", "n61"⟩ 3 [(.call ⟨"powbin", "n62"⟩ 1 [(.loc ⟨"powbin", "n63"⟩ 4), (.loc ⟨"powbin", "n64"⟩ 4), (.loc ⟨"powbin", "n65"⟩ 6)]), (.loc ⟨"powbin", "n66"⟩ 1), (.loc ⟨"powbin", "n67"⟩ 6), (.loc ⟨"powbin", "n68"⟩ 7)])), (1, (.call ⟨"powbin", "n69"⟩ 3 [(.call ⟨"powbin", "n70"⟩ 1 [(.loc ⟨"powbin", "n71"⟩ 4), (.loc ⟨"powbin", "n72"⟩ 4), (.loc ⟨"powbin", "n73"⟩ 6)]), (.loc ⟨"powbin", "n74"⟩ 1), (.loc ⟨"powbin", "n75"⟩ 6), (.loc ⟨"powbin", "n76"⟩ 7)])), (2, (.call ⟨"powbin", "n77"⟩ 3 [(.call ⟨"powbin", "n78"⟩ 1 [(.loc ⟨"powbin", "n79"⟩ 4), (.loc ⟨"powbin", "n80"⟩ 4), (.loc ⟨"powbin", "n81"⟩ 6)]), (.loc ⟨"powbin", "n82"⟩ 1), (.loc ⟨"powbin", "n83"⟩ 6), (.call ⟨"powbin", "n84"⟩ 1 [(.loc ⟨"powbin", "n85"⟩ 7), (.loc ⟨"powbin", "n86"⟩ 4), (.loc ⟨"powbin", "n87"⟩ 6)])]))] none)))] none))] none)

def «definition_powbin» : Def := ⟨"powbin", 4, .plain «body_powbin»⟩

-- 6571526573756c74 (UTF-8 hex)

def «body_eqResult» : List Rule :=
  [⟨[(.con0 ⟨"order", 3⟩ 1)], (.lit ⟨"eqResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"eqResult", "no"⟩ (.nat 0))⟩]

def «definition_eqResult» : Def := ⟨"eqResult", 1, .ruled «body_eqResult»⟩

-- 6c74526573756c74 (UTF-8 hex)

def «body_ltResult» : List Rule :=
  [⟨[(.con0 ⟨"order", 3⟩ 0)], (.lit ⟨"ltResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"ltResult", "no"⟩ (.nat 0))⟩]

def «definition_ltResult» : Def := ⟨"ltResult", 1, .ruled «body_ltResult»⟩

-- 6571 (UTF-8 hex)

def «body_eq» : Expr :=
  (.call ⟨"eq", "s0"⟩ 4 [(.prim ⟨"eq", "s1"⟩ .compare (.loc ⟨"eq", "s2"⟩ 0) (.loc ⟨"eq", "s3"⟩ 1))])

def «definition_eq» : Def := ⟨"eq", 2, .plain «body_eq»⟩

-- 6c74 (UTF-8 hex)

def «body_lt» : Expr :=
  (.call ⟨"lt", "s0"⟩ 5 [(.prim ⟨"lt", "s1"⟩ .compare (.loc ⟨"lt", "s2"⟩ 0) (.loc ⟨"lt", "s3"⟩ 1))])

def «definition_lt» : Def := ⟨"lt", 2, .plain «body_lt»⟩

-- 7374726f6e67 (UTF-8 hex)

def «body_strong» : Expr :=
  (.call ⟨"strong", "s0"⟩ 6 [(.call ⟨"strong", "s1"⟩ 2 [(.loc ⟨"strong", "s2"⟩ 1), (.prim ⟨"strong", "s3"⟩ .shr (.prim ⟨"strong", "s4"⟩ .sub (.loc ⟨"strong", "s5"⟩ 0) (.lit ⟨"strong", "s6"⟩ (.nat 1))) (.lit ⟨"strong", "s7"⟩ (.nat 1))), (.loc ⟨"strong", "s8"⟩ 0)]), (.prim ⟨"strong", "s9"⟩ .sub (.loc ⟨"strong", "s10"⟩ 0) (.lit ⟨"strong", "s11"⟩ (.nat 1)))])

def «definition_strong» : Def := ⟨"strong", 2, .plain «body_strong»⟩

-- 67617465 (UTF-8 hex)

def «body_gate» : Expr :=
  (.caseOf ⟨"gate", "s0"⟩ (.prim ⟨"gate", "s1"⟩ .compare (.prim ⟨"gate", "s2"⟩ .band (.call ⟨"gate", "s3"⟩ 7 [(.lit ⟨"gate", "s4"⟩ (.nat 0)), (.loc ⟨"gate", "s5"⟩ 2)]) (.prim ⟨"gate", "s6"⟩ .band (.call ⟨"gate", "s7"⟩ 7 [(.lit ⟨"gate", "s8"⟩ (.nat 0)), (.loc ⟨"gate", "s9"⟩ 1)]) (.prim ⟨"gate", "s10"⟩ .band (.call ⟨"gate", "s11"⟩ 6 [(.prim ⟨"gate", "s12"⟩ .band (.loc ⟨"gate", "s13"⟩ 1) (.lit ⟨"gate", "s14"⟩ (.nat 1))), (.lit ⟨"gate", "s15"⟩ (.nat 1))]) (.prim ⟨"gate", "s16"⟩ .band (.call ⟨"gate", "s17"⟩ 7 [(.loc ⟨"gate", "s18"⟩ 1), (.loc ⟨"gate", "s19"⟩ 4)]) (.prim ⟨"gate", "s20"⟩ .band (.call ⟨"gate", "s21"⟩ 6 [(.loc ⟨"gate", "s22"⟩ 0), (.prim ⟨"gate", "s23"⟩ .add (.prim ⟨"gate", "s24"⟩ .mul (.loc ⟨"gate", "s25"⟩ 1) (.loc ⟨"gate", "s26"⟩ 4)) (.lit ⟨"gate", "s27"⟩ (.nat 1)))]) (.prim ⟨"gate", "s28"⟩ .band (.call ⟨"gate", "s29"⟩ 7 [(.lit ⟨"gate", "s30"⟩ (.nat 0)), (.loc ⟨"gate", "s31"⟩ 3)]) (.call ⟨"gate", "s32"⟩ 7 [(.loc ⟨"gate", "s33"⟩ 3), (.loc ⟨"gate", "s34"⟩ 0)]))))))) (.lit ⟨"gate", "s35"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"gate", "s36"⟩ 8 [(.loc ⟨"gate", "s37"⟩ 1), (.loc ⟨"gate", "s38"⟩ 4)]))] (some (.lit ⟨"gate", "s39"⟩ (.nat 0))))

def «definition_gate» : Def := ⟨"gate", 5, .plain «body_gate»⟩

-- 766572696679 (UTF-8 hex)

def «body_verify» : Expr :=
  (.call ⟨"verify", "s0"⟩ 9 [(.loc ⟨"verify", "s1"⟩ 0), (.loc ⟨"verify", "s2"⟩ 1), (.loc ⟨"verify", "s3"⟩ 2), (.loc ⟨"verify", "s4"⟩ 3), (.prim ⟨"verify", "s5"⟩ .shl (.lit ⟨"verify", "s6"⟩ (.nat 1)) (.loc ⟨"verify", "s7"⟩ 2))])

def «definition_verify» : Def := ⟨"verify", 4, .plain «body_verify»⟩

-- 636865636b (UTF-8 hex)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "s0"⟩ (.prim ⟨"check", "s1"⟩ .compare (.prim ⟨"check", "s2"⟩ .band (.call ⟨"check", "s3"⟩ 6 [(.len ⟨"check", "s4"⟩ (.loc ⟨"check", "s5"⟩ 0)), (.lit ⟨"check", "s6"⟩ (.nat 4))]) (.prim ⟨"check", "s7"⟩ .band (.call ⟨"check", "s8"⟩ 6 [(.get ⟨"check", "s9"⟩ (.loc ⟨"check", "s10"⟩ 0) (.lit ⟨"check", "s11"⟩ (.nat 0))), (.get ⟨"check", "s12"⟩ (.loc ⟨"check", "s13"⟩ 0) (.lit ⟨"check", "s14"⟩ (.nat 0)))]) (.prim ⟨"check", "s15"⟩ .band (.call ⟨"check", "s16"⟩ 6 [(.get ⟨"check", "s17"⟩ (.loc ⟨"check", "s18"⟩ 0) (.lit ⟨"check", "s19"⟩ (.nat 1))), (.get ⟨"check", "s20"⟩ (.loc ⟨"check", "s21"⟩ 0) (.lit ⟨"check", "s22"⟩ (.nat 1)))]) (.prim ⟨"check", "s23"⟩ .band (.call ⟨"check", "s24"⟩ 6 [(.get ⟨"check", "s25"⟩ (.loc ⟨"check", "s26"⟩ 0) (.lit ⟨"check", "s27"⟩ (.nat 2))), (.get ⟨"check", "s28"⟩ (.loc ⟨"check", "s29"⟩ 0) (.lit ⟨"check", "s30"⟩ (.nat 2)))]) (.call ⟨"check", "s31"⟩ 6 [(.get ⟨"check", "s32"⟩ (.loc ⟨"check", "s33"⟩ 0) (.lit ⟨"check", "s34"⟩ (.nat 3))), (.get ⟨"check", "s35"⟩ (.loc ⟨"check", "s36"⟩ 0) (.lit ⟨"check", "s37"⟩ (.nat 3)))]))))) (.lit ⟨"check", "s38"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"check", "s39"⟩ 10 [(.get ⟨"check", "s40"⟩ (.loc ⟨"check", "s41"⟩ 1) (.lit ⟨"check", "s42"⟩ (.nat 0))), (.get ⟨"check", "s43"⟩ (.loc ⟨"check", "s44"⟩ 1) (.lit ⟨"check", "s45"⟩ (.nat 1))), (.get ⟨"check", "s46"⟩ (.loc ⟨"check", "s47"⟩ 1) (.lit ⟨"check", "s48"⟩ (.nat 2))), (.get ⟨"check", "s49"⟩ (.loc ⟨"check", "s50"⟩ 1) (.lit ⟨"check", "s51"⟩ (.nat 3)))]))] (some (.lit ⟨"check", "s52"⟩ (.nat 0))))

def «definition_check» : Def := ⟨"check", 1, .plain «body_check»⟩

def program : Program := ⟨[], [«definition_mul», «definition_mmul», «definition_pow», «definition_powbin», «definition_eqResult», «definition_ltResult», «definition_eq», «definition_lt», «definition_strong», «definition_gate», «definition_verify», «definition_check»], 11⟩

theorem «mul_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_mul») :=
  value_plain (d := «definition_mul») rfl rfl

#print axioms «mul_value»

theorem «mmul_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_mmul») :=
  value_plain (d := «definition_mmul») rfl rfl

#print axioms «mmul_value»

theorem «pow_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_pow») :=
  value_plain (d := «definition_pow») rfl rfl

#print axioms «pow_value»

theorem «powbin_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_powbin») :=
  value_plain (d := «definition_powbin») rfl rfl

#print axioms «powbin_value»

theorem «eqResult_value» (vs : List Value) : program.value 4 vs = ((firstMatch «body_eqResult» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_eqResult») rfl rfl

#print axioms «eqResult_value»

theorem «ltResult_value» (vs : List Value) : program.value 5 vs = ((firstMatch «body_ltResult» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_ltResult») rfl rfl

#print axioms «ltResult_value»

theorem «eq_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_eq») :=
  value_plain (d := «definition_eq») rfl rfl

#print axioms «eq_value»

theorem «lt_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_lt») :=
  value_plain (d := «definition_lt») rfl rfl

#print axioms «lt_value»

theorem «strong_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_strong») :=
  value_plain (d := «definition_strong») rfl rfl

#print axioms «strong_value»

theorem «gate_value» (vs : List Value) : program.value 9 vs = (ev program.value vs «body_gate») :=
  value_plain (d := «definition_gate») rfl rfl

#print axioms «gate_value»

theorem «verify_value» (vs : List Value) : program.value 10 vs = (ev program.value vs «body_verify») :=
  value_plain (d := «definition_verify») rfl rfl

#print axioms «verify_value»

theorem «check_value» (vs : List Value) : program.value 11 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

#print axioms «check_value»

end ProthGenerated
