import Graph692Candidate
namespace LoomE4.PolyCap700
open LoomE4.Poly692Candidate
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

inductive Tag700 where
 | loc | lit | call | cmp | add | sub | mul | divM | get | len | tup | caseOf | letIn | other
 deriving DecidableEq
def primTag : PrimOp→Tag700
 | .compare=>.cmp
 | .add=>.add
 | .sub=>.sub
 | .mul=>.mul
 | .divmod=>.divM
 | _=>.other
mutual
def tags : Expr→List Tag700
 | .loc ..=>[.loc]
 | .lit ..=>[.lit]
 | .letIn _ a b=>.letIn::(tags a++tags b)
 | .call _ _ es=>.call::tagsList es
 | .tup _ es=>.tup::tagsList es
 | .cas _ _ _ e=>.other::tags e
 | .caseOf _ e _ arms els=>.caseOf::(tags e++tagsArms arms++tagsElse els)
 | .prim _ op a b=>primTag op::(tags a++tags b)
 | .len _ e=>.len::tags e
 | .get _ a b=>.get::(tags a++tags b)
def tagsList : List Expr→List Tag700
 | []=>[]
 | e::es=>tags e++tagsList es
def tagsArms : List (Nat×Expr)→List Tag700
 | []=>[]
 | (_,e)::es=>tags e++tagsArms es
def tagsElse : Option Expr→List Tag700
 | none=>[]
 | some e=>tags e
end
def columns : List Tag700:=[.loc,.lit,.call,.cmp,.add,.sub,.mul,.divM,.get,.len,.tup,.caseOf,.letIn,.other]
def row (d:Def):List Nat:=
 match d.body with
 | .plain e=>columns.map (fun t=>(tags e).count t)
 | .ruled _=>[]
def expected : List (List Nat) := [[4, 3, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0],[12, 7, 1, 3, 0, 1, 0, 2, 2, 0, 0, 3, 0, 0],[4, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],[13, 6, 3, 1, 0, 1, 0, 4, 4, 0, 0, 1, 0, 0],[17, 10, 1, 1, 2, 2, 1, 7, 7, 0, 0, 1, 0, 0],[4, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],[7, 5, 1, 2, 1, 0, 1, 1, 1, 0, 0, 2, 0, 0],[9, 5, 1, 1, 1, 1, 1, 2, 2, 0, 0, 1, 0, 0],[23, 4, 4, 1, 1, 2, 2, 2, 2, 0, 0, 1, 3, 0],[27, 7, 4, 3, 2, 0, 2, 0, 0, 0, 0, 3, 0, 0],[8, 3, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],[15, 6, 2, 2, 2, 0, 0, 0, 3, 0, 0, 2, 1, 0],[50, 23, 6, 11, 4, 0, 1, 0, 3, 1, 0, 11, 4, 0],[9, 5, 1, 1, 1, 1, 1, 2, 2, 0, 0, 1, 0, 0],[29, 25, 1, 5, 2, 3, 5, 2, 7, 0, 6, 5, 2, 0],[13, 15, 1, 4, 1, 1, 0, 1, 6, 0, 0, 4, 1, 0],[41, 10, 4, 3, 5, 0, 2, 0, 4, 0, 0, 3, 1, 0],[7, 5, 1, 1, 3, 1, 2, 0, 0, 0, 0, 1, 0, 0],[81, 59, 13, 16, 12, 1, 9, 1, 7, 4, 0, 16, 14, 0]]
theorem inventory_exact : program.defs.map row=expected := by decide
#print axioms inventory_exact
end LoomE4.PolyCap700
