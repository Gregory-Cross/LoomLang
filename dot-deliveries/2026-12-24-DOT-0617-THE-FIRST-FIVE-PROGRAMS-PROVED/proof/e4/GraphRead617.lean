import Program01
import Program02
import Program03
import Program04
import Program05
open LoomE4
namespace ShelfRead617
def atom (s:String):String := toString s.utf8ByteSize ++ ":" ++ s
def line (xs:List String):String := String.join (xs.map atom) ++ "\n"
def site (s:Site):List String := [s.definition,s.occurrence]
def choice (c:Choice):List String := [c.name,toString c.count]
partial def val : Value → String
 | .nat n=>line ["N",toString n]
 | .tuple vs=>line ["T",toString vs.length]++String.join (vs.map val)
 | .case c j v=>line (["C"]++choice c++[toString j])++val v
def op : PrimOp→String
 | .add=>"add" | .sub=>"sub" | .compare=>"compare" | .band=>"and" | .bor=>"or" | .bxor=>"xor" | .shl=>"shl" | .shr=>"shr" | .mul=>"mul" | .divmod=>"divmod"
partial def expr : Expr→String
 | .loc s i=>line (site s++["local",toString i])
 | .lit s v=>line (site s++["literal"])++val v
 | .prim s o l r=>line (site s++["prim",op o])++expr l++expr r
 | .call s f es=>line (site s++["call",toString f,toString es.length])++String.join (es.map expr)
 | .get s t i=>line (site s++["get"])++expr t++expr i
 | .len s t=>line (site s++["length"])++expr t
 | .tup s es=>line (site s++["tuple",toString es.length])++String.join (es.map expr)
 | .letIn s a b=>line (site s++["let"])++expr a++expr b
 | .cas s c j e=>line (site s++["case"]++choice c++[toString j])++expr e
 | .caseOf s e c arms els=>line (site s++["case_of"]++choice c++[toString arms.length,if els.isSome then "1" else "0"])++expr e++String.join (arms.map (fun (j,b)=>line ["arm",toString j]++expr b))++(els.map expr).getD ""
def pat : Pattern→String
 | .var=>line ["var"]
 | .con0 c j=>line (["con0"]++choice c++[toString j])
 | .con1 c j p=>line (["con1"]++choice c++[toString j])++pat p
def rule (r:Rule):String := line ["rule",toString r.patterns.length]++String.join (r.patterns.map pat)++expr r.body
def defn (d:Def):String := line ["def",d.name,toString d.arity]++(match d.body with | .plain e=>line ["plain"]++expr e | .ruled rs=>line ["ruled",toString rs.length]++String.join (rs.map rule))
def dump (p:Program):String := line ["program",toString p.entry,toString p.declared.length,toString p.defs.length]++String.join (p.declared.map (fun c=>line (["choice"]++choice c)))++String.join (p.defs.map defn)
end ShelfRead617
def main:IO Unit := IO.print (String.join ([First01.program,First02.program,First03.program,First04.program,First05.program].map ShelfRead617.dump))
