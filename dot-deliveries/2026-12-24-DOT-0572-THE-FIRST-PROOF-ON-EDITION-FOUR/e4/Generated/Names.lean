import Shelf4.Meaning

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- 656e747279 (UTF-8 hex)

def «body_entry» : Expr :=
  (.call ⟨"entry", (String.ofList [Char.ofNat 114, Char.ofNat 111, Char.ofNat 111, Char.ofNat 116, Char.ofNat 32, Char.ofNat 187])⟩ 1 [(.loc ⟨"entry", (String.ofList [Char.ofNat 103, Char.ofNat 101, Char.ofNat 116, Char.ofNat 9])⟩ 0)])

def «definition_entry» : Def := ⟨"entry", 1, .plain «body_entry»⟩

-- 6620c2bb0a (UTF-8 hex)

def «ENC_626f64795f6620c2bb0a» : List Rule :=
  [⟨[.var], (.loc ⟨(String.ofList [Char.ofNat 102, Char.ofNat 32, Char.ofNat 187, Char.ofNat 10]), (String.ofList [Char.ofNat 115, Char.ofNat 105, Char.ofNat 116, Char.ofNat 101, Char.ofNat 128578])⟩ 0)⟩]

def «ENC_646566696e6974696f6e5f6620c2bb0a» : Def := ⟨(String.ofList [Char.ofNat 102, Char.ofNat 32, Char.ofNat 187, Char.ofNat 10]), 1, .ruled «ENC_626f64795f6620c2bb0a»⟩

-- 454e435f36353665373437323739 (UTF-8 hex)

def «body_ENC_656e747279» : Expr :=
  (.lit ⟨"ENC_656e747279", "literal "⟩ (.nat 0))

def «definition_ENC_656e747279» : Def := ⟨"ENC_656e747279", 1, .plain «body_ENC_656e747279»⟩

def program : Program := ⟨[⟨(String.ofList [Char.ofNat 21517]), 1⟩], [«definition_entry», «ENC_646566696e6974696f6e5f6620c2bb0a», «definition_ENC_656e747279»], 0⟩

theorem «entry_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_entry») :=
  value_plain (d := «definition_entry») rfl rfl

#print axioms «entry_value»

theorem «ENC_6620c2bb0a5f76616c7565» (vs : List Value) : program.value 1 vs = ((firstMatch «ENC_626f64795f6620c2bb0a» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «ENC_646566696e6974696f6e5f6620c2bb0a») rfl rfl

#print axioms «ENC_6620c2bb0a5f76616c7565»

theorem «ENC_454e435f363536653734373237395f76616c7565» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_ENC_656e747279») :=
  value_plain (d := «definition_ENC_656e747279») rfl rfl

#print axioms «ENC_454e435f363536653734373237395f76616c7565»

end Generated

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


def main : IO Unit := IO.print (Dump.program Generated.program)
