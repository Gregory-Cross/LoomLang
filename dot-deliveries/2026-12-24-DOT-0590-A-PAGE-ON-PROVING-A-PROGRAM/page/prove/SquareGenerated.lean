import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- square(n)

def «body_square» : Expr :=
  (.caseOf ⟨"square", "look"⟩ (.prim ⟨"square", "test"⟩ .compare (.loc ⟨"square", "n1"⟩ 0) (.lit ⟨"square", "z0"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.lit ⟨"square", "zero"⟩ (.nat 0)))] (some (.prim ⟨"square", "sum"⟩ .add (.call ⟨"square", "previous"⟩ 0 [(.prim ⟨"square", "smaller"⟩ .sub (.loc ⟨"square", "n2"⟩ 0) (.lit ⟨"square", "one1"⟩ (.nat 1)))]) (.prim ⟨"square", "odd"⟩ .sub (.prim ⟨"square", "twice"⟩ .add (.loc ⟨"square", "n3"⟩ 0) (.loc ⟨"square", "n4"⟩ 0)) (.lit ⟨"square", "one2"⟩ (.nat 1))))))

def «definition_square» : Def := ⟨"square", 1, .plain «body_square»⟩

def program : Program := ⟨[], [«definition_square»], 0⟩

theorem «square_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_square») :=
  value_plain (d := «definition_square») rfl rfl

#print axioms «square_value»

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
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare"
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
