import Shelf4.Meaning

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace PackedGenerated

-- 6571526573756c74 (UTF-8 hex)

def «body_eqResult» : List Rule :=
  [⟨[(.con0 ⟨"order", 3⟩ 1)], (.lit ⟨"eqResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"eqResult", "no"⟩ (.nat 0))⟩]

def «definition_eqResult» : Def := ⟨"eqResult", 1, .ruled «body_eqResult»⟩

-- 6c74526573756c74 (UTF-8 hex)

def «body_ltResult» : List Rule :=
  [⟨[(.con0 ⟨"order", 3⟩ 0)], (.lit ⟨"ltResult", "yes"⟩ (.nat 1))⟩, ⟨[.var], (.lit ⟨"ltResult", "no"⟩ (.nat 0))⟩]

def «definition_ltResult» : Def := ⟨"ltResult", 1, .ruled «body_ltResult»⟩

-- 626974 (UTF-8 hex)

def «body_bit» : Expr :=
  (.prim ⟨"bit", "s0"⟩ .band (.prim ⟨"bit", "s1"⟩ .shr (.loc ⟨"bit", "s2"⟩ 0) (.loc ⟨"bit", "s3"⟩ 1)) (.lit ⟨"bit", "s4"⟩ (.nat 1)))

def «definition_bit» : Def := ⟨"bit", 2, .plain «body_bit»⟩

-- 6c6f6f70 (UTF-8 hex)

def «body_loop» : Expr :=
  (.caseOf ⟨"loop", "s0"⟩ (.prim ⟨"loop", "s1"⟩ .compare (.loc ⟨"loop", "s2"⟩ 5) (.lit ⟨"loop", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.call ⟨"loop", "s4"⟩ 0 [(.prim ⟨"loop", "s5"⟩ .compare (.prim ⟨"loop", "s6"⟩ .band (.loc ⟨"loop", "s7"⟩ 5) (.loc ⟨"loop", "s8"⟩ 7)) (.loc ⟨"loop", "s9"⟩ 5))]))] (some (.letIn ⟨"loop", "s10"⟩ (.prim ⟨"loop", "s11"⟩ .sub (.loc ⟨"loop", "s12"⟩ 5) (.lit ⟨"loop", "s13"⟩ (.nat 1))) (.letIn ⟨"loop", "s14"⟩ (.get ⟨"loop", "s15"⟩ (.loc ⟨"loop", "s16"⟩ 2) (.loc ⟨"loop", "s17"⟩ 0)) (.letIn ⟨"loop", "s18"⟩ (.get ⟨"loop", "s19"⟩ (.loc ⟨"loop", "s20"⟩ 4) (.loc ⟨"loop", "s21"⟩ 1)) (.letIn ⟨"loop", "s22"⟩ (.call ⟨"loop", "s23"⟩ 2 [(.loc ⟨"loop", "s24"⟩ 6), (.loc ⟨"loop", "s25"⟩ 2)]) (.caseOf ⟨"loop", "s26"⟩ (.prim ⟨"loop", "s27"⟩ .compare (.call ⟨"loop", "s28"⟩ 0 [(.prim ⟨"loop", "s29"⟩ .compare (.prim ⟨"loop", "s30"⟩ .shr (.loc ⟨"loop", "s31"⟩ 2) (.loc ⟨"loop", "s32"⟩ 4)) (.lit ⟨"loop", "s33"⟩ (.nat 0)))]) (.lit ⟨"loop", "s34"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"loop", "s35"⟩ (.prim ⟨"loop", "s36"⟩ .compare (.prim ⟨"loop", "s37"⟩ .bor (.loc ⟨"loop", "s38"⟩ 1) (.call ⟨"loop", "s39"⟩ 0 [(.prim ⟨"loop", "s40"⟩ .compare (.prim ⟨"loop", "s41"⟩ .band (.loc ⟨"loop", "s42"⟩ 3) (.loc ⟨"loop", "s43"⟩ 9)) (.loc ⟨"loop", "s44"⟩ 3))])) (.lit ⟨"loop", "s45"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"loop", "s46"⟩ (.prim ⟨"loop", "s47"⟩ .compare (.call ⟨"loop", "s48"⟩ 0 [(.prim ⟨"loop", "s49"⟩ .compare (.loc ⟨"loop", "s50"⟩ 3) (.loc ⟨"loop", "s51"⟩ 3))]) (.lit ⟨"loop", "s52"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"loop", "s53"⟩ (.prim ⟨"loop", "s54"⟩ .compare (.loc ⟨"loop", "s55"⟩ 4) (.loc ⟨"loop", "s56"⟩ 7)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"loop", "s57"⟩ (.prim ⟨"loop", "s58"⟩ .compare (.call ⟨"loop", "s59"⟩ 2 [(.loc ⟨"loop", "s60"⟩ 6), (.loc ⟨"loop", "s61"⟩ 5)]) (.lit ⟨"loop", "s62"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"loop", "s63"⟩ (.prim ⟨"loop", "s64"⟩ .compare (.call ⟨"loop", "s65"⟩ 0 [(.prim ⟨"loop", "s66"⟩ .compare (.call ⟨"loop", "s67"⟩ 2 [(.loc ⟨"loop", "s68"⟩ 15), (.loc ⟨"loop", "s69"⟩ 6)]) (.lit ⟨"loop", "s70"⟩ (.nat 0)))]) (.lit ⟨"loop", "s71"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"loop", "s72"⟩ (.prim ⟨"loop", "s73"⟩ .compare (.call ⟨"loop", "s74"⟩ 0 [(.prim ⟨"loop", "s75"⟩ .compare (.prim ⟨"loop", "s76"⟩ .bxor (.loc ⟨"loop", "s77"⟩ 6) (.call ⟨"loop", "s78"⟩ 2 [(.loc ⟨"loop", "s79"⟩ 14), (.loc ⟨"loop", "s80"⟩ 7)])) (.lit ⟨"loop", "s81"⟩ (.nat 1)))]) (.lit ⟨"loop", "s82"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"loop", "s83"⟩ 3 [(.loc ⟨"loop", "s84"⟩ 11), (.loc ⟨"loop", "s85"⟩ 12), (.loc ⟨"loop", "s86"⟩ 13), (.loc ⟨"loop", "s87"⟩ 14), (.loc ⟨"loop", "s88"⟩ 15), (.loc ⟨"loop", "s89"⟩ 10), (.prim ⟨"loop", "s90"⟩ .bor (.loc ⟨"loop", "s91"⟩ 17) (.prim ⟨"loop", "s92"⟩ .shl (.lit ⟨"loop", "s93"⟩ (.nat 1)) (.loc ⟨"loop", "s94"⟩ 8)))]))] (some (.lit ⟨"loop", "s95"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s96"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s97"⟩ (.nat 0))))), (1, (.caseOf ⟨"loop", "s98"⟩ (.prim ⟨"loop", "s99"⟩ .compare (.call ⟨"loop", "s100"⟩ 0 [(.prim ⟨"loop", "s101"⟩ .compare (.loc ⟨"loop", "s102"⟩ 4) (.lit ⟨"loop", "s103"⟩ (.nat 0)))]) (.lit ⟨"loop", "s104"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"loop", "s105"⟩ 3 [(.loc ⟨"loop", "s106"⟩ 9), (.loc ⟨"loop", "s107"⟩ 10), (.loc ⟨"loop", "s108"⟩ 11), (.loc ⟨"loop", "s109"⟩ 12), (.loc ⟨"loop", "s110"⟩ 13), (.loc ⟨"loop", "s111"⟩ 8), (.loc ⟨"loop", "s112"⟩ 15)]))] (some (.lit ⟨"loop", "s113"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s114"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s115"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s116"⟩ (.nat 0)))))] (some (.lit ⟨"loop", "s117"⟩ (.nat 0))))))))))

def «definition_loop» : Def := ⟨"loop", 7, .plain «body_loop»⟩

-- 6d61696e (UTF-8 hex)

def «body_main» : Expr :=
  (.caseOf ⟨"main", "s0"⟩ (.prim ⟨"main", "s1"⟩ .compare (.call ⟨"main", "s2"⟩ 0 [(.prim ⟨"main", "s3"⟩ .compare (.len ⟨"main", "s4"⟩ (.loc ⟨"main", "s5"⟩ 0)) (.lit ⟨"main", "s6"⟩ (.nat 6)))]) (.lit ⟨"main", "s7"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.letIn ⟨"main", "s8"⟩ (.get ⟨"main", "s9"⟩ (.loc ⟨"main", "s10"⟩ 1) (.lit ⟨"main", "s11"⟩ (.nat 0))) (.letIn ⟨"main", "s12"⟩ (.get ⟨"main", "s13"⟩ (.loc ⟨"main", "s14"⟩ 2) (.lit ⟨"main", "s15"⟩ (.nat 1))) (.letIn ⟨"main", "s16"⟩ (.get ⟨"main", "s17"⟩ (.loc ⟨"main", "s18"⟩ 3) (.lit ⟨"main", "s19"⟩ (.nat 2))) (.letIn ⟨"main", "s20"⟩ (.get ⟨"main", "s21"⟩ (.loc ⟨"main", "s22"⟩ 4) (.lit ⟨"main", "s23"⟩ (.nat 3))) (.letIn ⟨"main", "s24"⟩ (.get ⟨"main", "s25"⟩ (.loc ⟨"main", "s26"⟩ 5) (.lit ⟨"main", "s27"⟩ (.nat 4))) (.letIn ⟨"main", "s28"⟩ (.get ⟨"main", "s29"⟩ (.loc ⟨"main", "s30"⟩ 6) (.lit ⟨"main", "s31"⟩ (.nat 5))) (.caseOf ⟨"main", "s32"⟩ (.prim ⟨"main", "s33"⟩ .compare (.call ⟨"main", "s34"⟩ 0 [(.prim ⟨"main", "s35"⟩ .compare (.len ⟨"main", "s36"⟩ (.loc ⟨"main", "s37"⟩ 3)) (.loc ⟨"main", "s38"⟩ 5))]) (.lit ⟨"main", "s39"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"main", "s40"⟩ (.prim ⟨"main", "s41"⟩ .compare (.call ⟨"main", "s42"⟩ 0 [(.prim ⟨"main", "s43"⟩ .compare (.len ⟨"main", "s44"⟩ (.loc ⟨"main", "s45"⟩ 3)) (.loc ⟨"main", "s46"⟩ 6))]) (.lit ⟨"main", "s47"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"main", "s48"⟩ (.prim ⟨"main", "s49"⟩ .compare (.call ⟨"main", "s50"⟩ 0 [(.prim ⟨"main", "s51"⟩ .compare (.loc ⟨"main", "s52"⟩ 6) (.loc ⟨"main", "s53"⟩ 6))]) (.lit ⟨"main", "s54"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"main", "s55"⟩ (.prim ⟨"main", "s56"⟩ .compare (.call ⟨"main", "s57"⟩ 0 [(.prim ⟨"main", "s58"⟩ .compare (.prim ⟨"main", "s59"⟩ .shr (.loc ⟨"main", "s60"⟩ 4) (.loc ⟨"main", "s61"⟩ 8)) (.lit ⟨"main", "s62"⟩ (.nat 0)))]) (.lit ⟨"main", "s63"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"main", "s64"⟩ (.prim ⟨"main", "s65"⟩ .compare (.call ⟨"main", "s66"⟩ 0 [(.prim ⟨"main", "s67"⟩ .compare (.prim ⟨"main", "s68"⟩ .shr (.loc ⟨"main", "s69"⟩ 4) (.loc ⟨"main", "s70"⟩ 8)) (.lit ⟨"main", "s71"⟩ (.nat 0)))]) (.lit ⟨"main", "s72"⟩ (.nat 1))) ⟨"order", 3⟩ [(1, (.call ⟨"main", "s73"⟩ 3 [(.loc ⟨"main", "s74"⟩ 9), (.loc ⟨"main", "s75"⟩ 8), (.loc ⟨"main", "s76"⟩ 7), (.loc ⟨"main", "s77"⟩ 6), (.loc ⟨"main", "s78"⟩ 5), (.loc ⟨"main", "s79"⟩ 10), (.lit ⟨"main", "s80"⟩ (.nat 0))]))] (some (.lit ⟨"main", "s81"⟩ (.nat 0)))))] (some (.lit ⟨"main", "s82"⟩ (.nat 0)))))] (some (.lit ⟨"main", "s83"⟩ (.nat 0)))))] (some (.lit ⟨"main", "s84"⟩ (.nat 0)))))] (some (.lit ⟨"main", "s85"⟩ (.nat 0)))))))))))] (some (.lit ⟨"main", "s86"⟩ (.nat 0))))

def «definition_main» : Def := ⟨"main", 1, .plain «body_main»⟩

def program : Program := ⟨[], [«definition_eqResult», «definition_ltResult», «definition_bit», «definition_loop», «definition_main»], 4⟩

theorem «eqResult_value» (vs : List Value) : program.value 0 vs = ((firstMatch «body_eqResult» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_eqResult») rfl rfl

#print axioms «eqResult_value»

theorem «ltResult_value» (vs : List Value) : program.value 1 vs = ((firstMatch «body_ltResult» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_ltResult») rfl rfl

#print axioms «ltResult_value»

theorem «bit_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_bit») :=
  value_plain (d := «definition_bit») rfl rfl

#print axioms «bit_value»

theorem «loop_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_loop») :=
  value_plain (d := «definition_loop») rfl rfl

#print axioms «loop_value»

theorem «main_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_main») :=
  value_plain (d := «definition_main») rfl rfl

#print axioms «main_value»

end PackedGenerated

namespace Dump
def atom (s : String) : String := toString s.utf8ByteSize ++ ":" ++ s
def row (xs : List String) : String := String.join (xs.map atom) ++ "\n"
def c (x : Choice) : List String := [x.name,toString x.count]
partial def value : Value → String
  | .nat n => row ["nat",toString n]
  | .tuple vs => row ["tuple",toString vs.length] ++ String.join (vs.map value)
  | .case ch j v => row (["case"] ++ c ch ++ [toString j]) ++ value v
def at_ (s : Site) := [s.definition,s.occurrence]
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare" | .band => "and" | .bor => "or" | .bxor => "xor" | .shl => "shl" | .shr => "shr" | .mul => "mul" | .divmod => "divmod"
partial def walk : Expr → String
  | .loc s i => row (at_ s ++ ["local",toString i])
  | .lit s v => row (at_ s ++ ["literal"]) ++ value v
  | .letIn s x y => row (at_ s ++ ["let"]) ++ walk x ++ walk y
  | .call s f es => row (at_ s ++ ["call",toString f,toString es.length]) ++ String.join (es.map walk)
  | .tup s es => row (at_ s ++ ["tuple",toString es.length]) ++ String.join (es.map walk)
  | .cas s ch j e => row (at_ s ++ ["case"] ++ c ch ++ [toString j]) ++ walk e
  | .caseOf s e ch arms els =>
    row (at_ s ++ ["case_of"] ++ c ch ++ [toString arms.length,if els.isSome then "1" else "0"])
    ++ walk e ++ String.join (arms.map fun (j,b) => row ["arm",toString j] ++ walk b)
    ++ (match els with | some b => walk b | none => "")
  | .prim s o l r => row (at_ s ++ ["prim",op o]) ++ walk l ++ walk r
  | .len s t => row (at_ s ++ ["length"]) ++ walk t
  | .get s t i => row (at_ s ++ ["get"]) ++ walk t ++ walk i
def pattern : Pattern → String
  | .var => row ["var"]
  | .con0 ch j => row (["con0"] ++ c ch ++ [toString j])
  | .con1 ch j p => row (["con1"] ++ c ch ++ [toString j]) ++ pattern p
def rule (r : Rule) : String := row ["rule",toString r.patterns.length] ++ String.join (r.patterns.map pattern) ++ walk r.body
def defn (d : Def) : String := row ["definition",d.name,toString d.arity] ++ match d.body with
  | .plain e => row ["plain"] ++ walk e
  | .ruled rs => row ["ruled",toString rs.length] ++ String.join (rs.map rule)
def program (p : Program) : String :=
  row ["entry",toString p.entry,toString p.declared.length,toString p.defs.length] ++
  String.join (p.declared.map fun x => row ("declared" :: c x)) ++ String.join (p.defs.map defn)
end Dump


def main : IO Unit := IO.print (Dump.program PackedGenerated.program)
