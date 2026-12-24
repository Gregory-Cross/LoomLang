import Shelf4.Meaning

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace SmallSevenGenerated

-- 6d61696e (UTF-8 hex)

def «body_main» : Expr :=
  (.letIn ⟨"main", "a"⟩ (.get ⟨"main", "a1"⟩ (.loc ⟨"main", "p1"⟩ 0) (.lit ⟨"main", "i0"⟩ (.nat 0))) (.letIn ⟨"main", "b"⟩ (.get ⟨"main", "b1"⟩ (.loc ⟨"main", "p2"⟩ 1) (.lit ⟨"main", "i1"⟩ (.nat 1))) (.call ⟨"main", "ask"⟩ 1 [(.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a3"⟩ 1) (.loc ⟨"main", "b3"⟩ 0)), (.loc ⟨"main", "a4"⟩ 1), (.loc ⟨"main", "b4"⟩ 0)])))

def «definition_main» : Def := ⟨"main", 1, .plain «body_main»⟩

-- 6d696e7573 (UTF-8 hex)

def «body_minus» : List Rule :=
  [⟨[(.con0 ⟨"order", 3⟩ 1), .var, .var], (.lit ⟨"minus", "same"⟩ (.nat 0))⟩, ⟨[(.con0 ⟨"order", 3⟩ 2), .var, .var], (.prim ⟨"minus", "less"⟩ .sub (.loc ⟨"minus", "m"⟩ 0) (.loc ⟨"minus", "n"⟩ 1))⟩]

def «definition_minus» : Def := ⟨"minus", 3, .ruled «body_minus»⟩

def program : Program := ⟨[], [«definition_main», «definition_minus»], 0⟩

theorem «main_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_main») :=
  value_plain (d := «definition_main») rfl rfl

#print axioms «main_value»

theorem «minus_value» (vs : List Value) : program.value 1 vs = ((firstMatch «body_minus» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_minus») rfl rfl

#print axioms «minus_value»

end SmallSevenGenerated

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


def main : IO Unit := IO.print (Dump.program SmallSevenGenerated.program)
