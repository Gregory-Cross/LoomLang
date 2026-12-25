import Shelf4.Network.Answered
/-
The program of `examples/22-circuits`, as the audit compares it with that file. Its definitions 0 to 16 are those of program 18;
  new are

17 gateValid  1 if all gates from the k-th on are right      21 canswer  yes, or no with a place of the mask
18 gateOp     one gate, on two numbers of 2^n digits         22 crun     the whole calculation for a right question
19 inputs     the input lines, as numbers of 2^n digits      23 circuit  the entry: looks at the shape, then the gates
20 gates      all gates from the k-th on
-/
namespace LoomE4.Circuits
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def body_gateValid: Expr := (.caseOf ⟨"gateValid", "s0"⟩ (.prim ⟨"gateValid", "s1"⟩ .compare (.call ⟨"gateValid", "s2"⟩ 2 [(.loc
  ⟨"gateValid", "s3"⟩ 3), (.loc ⟨"gateValid", "s4"⟩ 2)]) (.lit ⟨"gateValid", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.lit ⟨"gateValid",
  "s6"⟩ (.nat 1)))] (some (.letIn ⟨"gateValid", "s7"⟩ (.get ⟨"gateValid", "s8"⟩ (.loc ⟨"gateValid", "s9"⟩ 1) (.loc ⟨"gateValid",
  "s10"⟩ 3)) (.caseOf ⟨"gateValid", "s11"⟩ (.prim ⟨"gateValid", "s12"⟩ .compare (.call ⟨"gateValid", "s13"⟩ 2 [(.len ⟨"gateValid",
  "s14"⟩ (.loc ⟨"gateValid", "s15"⟩ 0)), (.lit ⟨"gateValid", "s16"⟩ (.nat 3))]) (.lit ⟨"gateValid", "s17"⟩ (.nat 1))) ⟨"order", 3⟩
  [(1,(.letIn ⟨"gateValid", "s18"⟩ (.get ⟨"gateValid", "s19"⟩ (.loc ⟨"gateValid", "s20"⟩ 1) (.lit ⟨"gateValid", "s21"⟩ (.nat 0)))
  (.letIn ⟨"gateValid", "s22"⟩ (.get ⟨"gateValid", "s23"⟩ (.loc ⟨"gateValid", "s24"⟩ 2) (.lit ⟨"gateValid", "s25"⟩ (.nat 1)))
  (.letIn ⟨"gateValid", "s26"⟩ (.get ⟨"gateValid", "s27"⟩ (.loc ⟨"gateValid", "s28"⟩ 3) (.lit ⟨"gateValid", "s29"⟩ (.nat 2)))
  (.caseOf ⟨"gateValid", "s30"⟩ (.prim ⟨"gateValid", "s31"⟩ .compare (.call ⟨"gateValid", "s32"⟩ 3 [(.loc ⟨"gateValid", "s33"⟩ 2),
  (.lit ⟨"gateValid", "s34"⟩ (.nat 4))]) (.lit ⟨"gateValid", "s35"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"gateValid", "s36"⟩
  (.prim ⟨"gateValid", "s37"⟩ .compare (.call ⟨"gateValid", "s38"⟩ 3 [(.loc ⟨"gateValid", "s39"⟩ 2), (.prim ⟨"gateValid", "s40"⟩
  .add (.loc ⟨"gateValid", "s41"⟩ 6) (.loc ⟨"gateValid", "s42"⟩ 9))]) (.lit ⟨"gateValid", "s43"⟩ (.nat 1))) ⟨"order", 3⟩
  [(1,(.caseOf ⟨"gateValid", "s44"⟩ (.prim ⟨"gateValid", "s45"⟩ .compare (.call ⟨"gateValid", "s46"⟩ 3 [(.loc ⟨"gateValid", "s47"⟩
  2), (.prim ⟨"gateValid", "s48"⟩ .add (.loc ⟨"gateValid", "s49"⟩ 7) (.loc ⟨"gateValid", "s50"⟩ 10))]) (.lit ⟨"gateValid", "s51"⟩
  (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"gateValid", "s52"⟩ (.prim ⟨"gateValid", "s53"⟩ .compare (.call ⟨"gateValid", "s54"⟩ 2
  [(.loc ⟨"gateValid", "s55"⟩ 5), (.lit ⟨"gateValid", "s56"⟩ (.nat 3))]) (.lit ⟨"gateValid", "s57"⟩ (.nat 1))) ⟨"order", 3⟩
  [(1,(.caseOf ⟨"gateValid", "s58"⟩ (.prim ⟨"gateValid", "s59"⟩ .compare (.call ⟨"gateValid", "s60"⟩ 2 [(.loc ⟨"gateValid", "s61"⟩
  5), (.loc ⟨"gateValid", "s62"⟩ 4)]) (.lit ⟨"gateValid", "s63"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"gateValid", "s64"⟩ 17 [(.loc
  ⟨"gateValid", "s65"⟩ 10), (.loc ⟨"gateValid", "s66"⟩ 11), (.loc ⟨"gateValid", "s67"⟩ 12), (.prim ⟨"gateValid", "s68"⟩ .add (.loc
  ⟨"gateValid", "s69"⟩ 13) (.lit ⟨"gateValid", "s70"⟩ (.nat 1)))]))] (some (.lit ⟨"gateValid", "s71"⟩ (.nat 0)))))] (some (.call
  ⟨"gateValid", "s72"⟩ 17 [(.loc ⟨"gateValid", "s73"⟩ 8), (.loc ⟨"gateValid", "s74"⟩ 9), (.loc ⟨"gateValid", "s75"⟩ 10), (.prim
  ⟨"gateValid", "s76"⟩ .add (.loc ⟨"gateValid", "s77"⟩ 11) (.lit ⟨"gateValid", "s78"⟩ (.nat 1)))]))))] (some (.lit ⟨"gateValid",
  "s79"⟩ (.nat 0)))))] (some (.lit ⟨"gateValid", "s80"⟩ (.nat 0)))))] (some (.lit ⟨"gateValid", "s81"⟩ (.nat 0))))))))] (some
  (.lit ⟨"gateValid", "s82"⟩ (.nat 0)))))))
def def_gateValid: Def := ⟨"gateValid",4,.plain body_gateValid⟩
def body_gateOp: Expr := (.caseOf ⟨"gateOp", "s0"⟩ (.prim ⟨"gateOp", "s1"⟩ .compare (.call ⟨"gateOp", "s2"⟩ 2 [(.loc ⟨"gateOp",
  "s3"⟩ 0), (.lit ⟨"gateOp", "s4"⟩ (.nat 0))]) (.lit ⟨"gateOp", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.prim ⟨"gateOp", "s6"⟩ .band
  (.loc ⟨"gateOp", "s7"⟩ 2) (.loc ⟨"gateOp", "s8"⟩ 3)))] (some (.caseOf ⟨"gateOp", "s9"⟩ (.prim ⟨"gateOp", "s10"⟩ .compare (.call
  ⟨"gateOp", "s11"⟩ 2 [(.loc ⟨"gateOp", "s12"⟩ 0), (.lit ⟨"gateOp", "s13"⟩ (.nat 1))]) (.lit ⟨"gateOp", "s14"⟩ (.nat 1)))
  ⟨"order", 3⟩ [(1,(.prim ⟨"gateOp", "s15"⟩ .bor (.loc ⟨"gateOp", "s16"⟩ 2) (.loc ⟨"gateOp", "s17"⟩ 3)))] (some (.caseOf
  ⟨"gateOp", "s18"⟩ (.prim ⟨"gateOp", "s19"⟩ .compare (.call ⟨"gateOp", "s20"⟩ 2 [(.loc ⟨"gateOp", "s21"⟩ 0), (.lit ⟨"gateOp",
  "s22"⟩ (.nat 2))]) (.lit ⟨"gateOp", "s23"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.prim ⟨"gateOp", "s24"⟩ .bxor (.loc ⟨"gateOp", "s25"⟩ 2)
  (.loc ⟨"gateOp", "s26"⟩ 3)))] (some (.prim ⟨"gateOp", "s27"⟩ .bxor (.loc ⟨"gateOp", "s28"⟩ 1) (.loc ⟨"gateOp", "s29"⟩ 3))))))))
def def_gateOp: Def := ⟨"gateOp",4,.plain body_gateOp⟩
def body_inputs: Expr := (.caseOf ⟨"inputs", "s0"⟩ (.prim ⟨"inputs", "s1"⟩ .compare (.call ⟨"inputs", "s2"⟩ 2 [(.loc ⟨"inputs",
  "s3"⟩ 0), (.loc ⟨"inputs", "s4"⟩ 1)]) (.lit ⟨"inputs", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.loc ⟨"inputs", "s6"⟩ 4))] (some
  (.call ⟨"inputs", "s7"⟩ 19 [(.prim ⟨"inputs", "s8"⟩ .add (.loc ⟨"inputs", "s9"⟩ 0) (.lit ⟨"inputs", "s10"⟩ (.nat 1))), (.loc
  ⟨"inputs", "s11"⟩ 1), (.loc ⟨"inputs", "s12"⟩ 2), (.tup ⟨"inputs", "s13"⟩ [(.call ⟨"inputs", "s14"⟩ 5 [(.prim ⟨"inputs", "s15"⟩
  .shl (.lit ⟨"inputs", "s16"⟩ (.nat 1)) (.loc ⟨"inputs", "s17"⟩ 0)), (.loc ⟨"inputs", "s18"⟩ 2)]), (.loc ⟨"inputs", "s19"⟩
  3)])])))
def def_inputs: Def := ⟨"inputs",4,.plain body_inputs⟩
def body_gates: Expr := (.caseOf ⟨"gates", "s0"⟩ (.prim ⟨"gates", "s1"⟩ .compare (.call ⟨"gates", "s2"⟩ 2 [(.loc ⟨"gates", "s3"⟩
  3), (.loc ⟨"gates", "s4"⟩ 2)]) (.lit ⟨"gates", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.loc ⟨"gates", "s6"⟩ 5))] (some (.letIn
  ⟨"gates", "s7"⟩ (.get ⟨"gates", "s8"⟩ (.loc ⟨"gates", "s9"⟩ 1) (.loc ⟨"gates", "s10"⟩ 3)) (.letIn ⟨"gates", "s11"⟩ (.call
  ⟨"gates", "s12"⟩ 7 [(.loc ⟨"gates", "s13"⟩ 5), (.prim ⟨"gates", "s14"⟩ .sub (.prim ⟨"gates", "s15"⟩ .sub (.prim ⟨"gates", "s16"⟩
  .add (.loc ⟨"gates", "s17"⟩ 1) (.loc ⟨"gates", "s18"⟩ 4)) (.lit ⟨"gates", "s19"⟩ (.nat 1))) (.get ⟨"gates", "s20"⟩ (.loc
  ⟨"gates", "s21"⟩ 0) (.lit ⟨"gates", "s22"⟩ (.nat 1))))]) (.letIn ⟨"gates", "s23"⟩ (.call ⟨"gates", "s24"⟩ 7 [(.loc ⟨"gates",
  "s25"⟩ 6), (.prim ⟨"gates", "s26"⟩ .sub (.prim ⟨"gates", "s27"⟩ .sub (.prim ⟨"gates", "s28"⟩ .add (.loc ⟨"gates", "s29"⟩ 2)
  (.loc ⟨"gates", "s30"⟩ 5)) (.lit ⟨"gates", "s31"⟩ (.nat 1))) (.get ⟨"gates", "s32"⟩ (.loc ⟨"gates", "s33"⟩ 1) (.lit ⟨"gates",
  "s34"⟩ (.nat 2))))]) (.call ⟨"gates", "s35"⟩ 20 [(.loc ⟨"gates", "s36"⟩ 3), (.loc ⟨"gates", "s37"⟩ 4), (.loc ⟨"gates", "s38"⟩
  5), (.prim ⟨"gates", "s39"⟩ .add (.loc ⟨"gates", "s40"⟩ 6) (.lit ⟨"gates", "s41"⟩ (.nat 1))), (.tup ⟨"gates", "s42"⟩ [(.call
  ⟨"gates", "s43"⟩ 18 [(.get ⟨"gates", "s44"⟩ (.loc ⟨"gates", "s45"⟩ 2) (.lit ⟨"gates", "s46"⟩ (.nat 0))), (.loc ⟨"gates", "s47"⟩
  1), (.loc ⟨"gates", "s48"⟩ 0), (.loc ⟨"gates", "s49"⟩ 8)]), (.loc ⟨"gates", "s50"⟩ 7)]), (.loc ⟨"gates", "s51"⟩ 8)]))))))
def def_gates: Def := ⟨"gates",6,.plain body_gates⟩
def body_canswer: Expr := (.caseOf ⟨"canswer", "s0"⟩ (.prim ⟨"canswer", "s1"⟩ .compare (.call ⟨"canswer", "s2"⟩ 2 [(.loc
  ⟨"canswer", "s3"⟩ 0), (.lit ⟨"canswer", "s4"⟩ (.nat 0))]) (.lit ⟨"canswer", "s5"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.cas ⟨"canswer",
  "s6"⟩ ⟨"circuit", 2⟩ 0 (.lit ⟨"canswer", "s7"⟩ (.tuple []))))] (some (.cas ⟨"canswer", "s8"⟩ ⟨"circuit", 2⟩ 1 (.call ⟨"canswer",
  "s9"⟩ 13 [(.loc ⟨"canswer", "s10"⟩ 0), (.loc ⟨"canswer", "s11"⟩ 1), (.lit ⟨"canswer", "s12"⟩ (.nat 0))]))))
def def_canswer: Def := ⟨"canswer",2,.plain body_canswer⟩
def body_crun: Expr := (.letIn ⟨"crun", "s0"⟩ (.prim ⟨"crun", "s1"⟩ .shl (.lit ⟨"crun", "s2"⟩ (.nat 1)) (.loc ⟨"crun", "s3"⟩ 0))
  (.letIn ⟨"crun", "s4"⟩ (.prim ⟨"crun", "s5"⟩ .sub (.prim ⟨"crun", "s6"⟩ .shl (.lit ⟨"crun", "s7"⟩ (.nat 1)) (.loc ⟨"crun", "s8"⟩
  0)) (.lit ⟨"crun", "s9"⟩ (.nat 1))) (.letIn ⟨"crun", "s10"⟩ (.call ⟨"crun", "s11"⟩ 19 [(.lit ⟨"crun", "s12"⟩ (.nat 0)), (.loc
  ⟨"crun", "s13"⟩ 2), (.loc ⟨"crun", "s14"⟩ 1), (.lit ⟨"crun", "s15"⟩ (.tuple []))]) (.letIn ⟨"crun", "s16"⟩ (.get ⟨"crun", "s17"⟩
  (.call ⟨"crun", "s18"⟩ 20 [(.loc ⟨"crun", "s19"⟩ 3), (.loc ⟨"crun", "s20"⟩ 4), (.loc ⟨"crun", "s21"⟩ 6), (.lit ⟨"crun", "s22"⟩
  (.nat 0)), (.loc ⟨"crun", "s23"⟩ 0), (.loc ⟨"crun", "s24"⟩ 1)]) (.lit ⟨"crun", "s25"⟩ (.nat 0))) (.letIn ⟨"crun", "s26"⟩ (.get
  ⟨"crun", "s27"⟩ (.call ⟨"crun", "s28"⟩ 20 [(.loc ⟨"crun", "s29"⟩ 4), (.loc ⟨"crun", "s30"⟩ 6), (.loc ⟨"crun", "s31"⟩ 8), (.lit
  ⟨"crun", "s32"⟩ (.nat 0)), (.loc ⟨"crun", "s33"⟩ 1), (.loc ⟨"crun", "s34"⟩ 2)]) (.lit ⟨"crun", "s35"⟩ (.nat 0))) (.call ⟨"crun",
  "s36"⟩ 21 [(.prim ⟨"crun", "s37"⟩ .bxor (.loc ⟨"crun", "s38"⟩ 1) (.loc ⟨"crun", "s39"⟩ 0)), (.loc ⟨"crun", "s40"⟩ 4)]))))))
def def_crun: Def := ⟨"crun",5,.plain body_crun⟩
def body_circuit: Expr := (.caseOf ⟨"circuit", "s0"⟩ (.prim ⟨"circuit", "s1"⟩ .compare (.call ⟨"circuit", "s2"⟩ 2 [(.len
  ⟨"circuit", "s3"⟩ (.loc ⟨"circuit", "s4"⟩ 0)), (.lit ⟨"circuit", "s5"⟩ (.nat 3))]) (.lit ⟨"circuit", "s6"⟩ (.nat 1))) ⟨"order",
  3⟩ [(1,(.letIn ⟨"circuit", "s7"⟩ (.get ⟨"circuit", "s8"⟩ (.loc ⟨"circuit", "s9"⟩ 1) (.lit ⟨"circuit", "s10"⟩ (.nat 0))) (.letIn
  ⟨"circuit", "s11"⟩ (.get ⟨"circuit", "s12"⟩ (.loc ⟨"circuit", "s13"⟩ 2) (.lit ⟨"circuit", "s14"⟩ (.nat 1))) (.letIn ⟨"circuit",
  "s15"⟩ (.get ⟨"circuit", "s16"⟩ (.loc ⟨"circuit", "s17"⟩ 3) (.lit ⟨"circuit", "s18"⟩ (.nat 2))) (.letIn ⟨"circuit", "s19"⟩ (.len
  ⟨"circuit", "s20"⟩ (.loc ⟨"circuit", "s21"⟩ 1)) (.letIn ⟨"circuit", "s22"⟩ (.len ⟨"circuit", "s23"⟩ (.loc ⟨"circuit", "s24"⟩ 1))
  (.caseOf ⟨"circuit", "s25"⟩ (.prim ⟨"circuit", "s26"⟩ .compare (.call ⟨"circuit", "s27"⟩ 3 [(.lit ⟨"circuit", "s28"⟩ (.nat 0)),
  (.loc ⟨"circuit", "s29"⟩ 4)]) (.lit ⟨"circuit", "s30"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"circuit", "s31"⟩ (.prim
  ⟨"circuit", "s32"⟩ .compare (.call ⟨"circuit", "s33"⟩ 2 [(.loc ⟨"circuit", "s34"⟩ 2), (.loc ⟨"circuit", "s35"⟩ 2)]) (.lit
  ⟨"circuit", "s36"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"circuit", "s37"⟩ (.prim ⟨"circuit", "s38"⟩ .compare (.call ⟨"circuit",
  "s39"⟩ 2 [(.loc ⟨"circuit", "s40"⟩ 2), (.loc ⟨"circuit", "s41"⟩ 2)]) (.lit ⟨"circuit", "s42"⟩ (.nat 1))) ⟨"order", 3⟩
  [(1,(.caseOf ⟨"circuit", "s43"⟩ (.prim ⟨"circuit", "s44"⟩ .compare (.call ⟨"circuit", "s45"⟩ 17 [(.loc ⟨"circuit", "s46"⟩ 7),
  (.loc ⟨"circuit", "s47"⟩ 6), (.loc ⟨"circuit", "s48"⟩ 4), (.lit ⟨"circuit", "s49"⟩ (.nat 0))]) (.lit ⟨"circuit", "s50"⟩ (.nat
  1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"circuit", "s51"⟩ (.prim ⟨"circuit", "s52"⟩ .compare (.call ⟨"circuit", "s53"⟩ 17 [(.loc
  ⟨"circuit", "s54"⟩ 8), (.loc ⟨"circuit", "s55"⟩ 6), (.loc ⟨"circuit", "s56"⟩ 4), (.lit ⟨"circuit", "s57"⟩ (.nat 0))]) (.lit
  ⟨"circuit", "s58"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"circuit", "s59"⟩ 22 [(.loc ⟨"circuit", "s60"⟩ 9), (.loc ⟨"circuit",
  "s61"⟩ 8), (.loc ⟨"circuit", "s62"⟩ 7), (.loc ⟨"circuit", "s63"⟩ 6), (.loc ⟨"circuit", "s64"⟩ 5)]))] (some (.lit ⟨"circuit",
  "s65"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some (.lit ⟨"circuit", "s66"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some
  (.lit ⟨"circuit", "s67"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))))] (some (.lit ⟨"circuit", "s68"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple
  []))))))] (some (.lit ⟨"circuit", "s69"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))))))))))] (some (.lit ⟨"circuit", "s70"⟩ (.case
  ⟨"truth", 2⟩ 0 (.tuple [])))))
def def_circuit: Def := ⟨"circuit",1,.plain body_circuit⟩
def program : Program := ⟨[⟨"sorting",2⟩,⟨"circuit",2⟩],Network.program.defs ++
  [def_gateValid,def_gateOp,def_inputs,def_gates,def_canswer,def_crun,def_circuit],23⟩
theorem val_gateValid (vs:List Value): program.value 17 vs=ev program.value vs body_gateValid := value_plain (d:=def_gateValid)
  rfl rfl
theorem val_gateOp (vs:List Value): program.value 18 vs=ev program.value vs body_gateOp := value_plain (d:=def_gateOp) rfl rfl
theorem val_inputs (vs:List Value): program.value 19 vs=ev program.value vs body_inputs := value_plain (d:=def_inputs) rfl rfl
theorem val_gates (vs:List Value): program.value 20 vs=ev program.value vs body_gates := value_plain (d:=def_gates) rfl rfl
theorem val_canswer (vs:List Value): program.value 21 vs=ev program.value vs body_canswer := value_plain (d:=def_canswer) rfl rfl
theorem val_crun (vs:List Value): program.value 22 vs=ev program.value vs body_crun := value_plain (d:=def_crun) rfl rfl
theorem val_circuit (vs:List Value): program.value 23 vs=ev program.value vs body_circuit := value_plain (d:=def_circuit) rfl rfl
end LoomE4.Circuits
