import Shelf.Prime.PrimeProgram
/- My own printer of the program that the theorem speaks of, in the lines of read08.py. Run: lake env lean Dump08.lean -/
open LoomE3
namespace Dump08
partial def value : Value → String
  | .nat n => toString n
  | .tuple vs => "<" ++ ",".intercalate (vs.map value) ++ ">"
  | .case c j v => s!"{c.name}/{c.count}.{j}({value v})"
def at_ (s : Site) : String := s!"{s.definition}.{s.occurrence}"
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare"
partial def walk : Expr → Array String → Array String
  | .loc s i, a => a.push s!"{at_ s} local {i}"
  | .lit s v, a => a.push s!"{at_ s} literal {value v}"
  | .letIn s x y, a => walk y (walk x (a.push s!"{at_ s} let"))
  | .call s f es, a => es.foldl (fun a e => walk e a) (a.push s!"{at_ s} call {f} {es.length}")
  | .tup s es, a => es.foldl (fun a e => walk e a) (a.push s!"{at_ s} tuple {es.length}")
  | .cas s c j e, a => walk e (a.push s!"{at_ s} case {c.name}/{c.count}.{j}")
  | .caseOf s e c arms els, a =>
    let a := walk e (a.push s!"{at_ s} case_of {c.name}/{c.count} arms {arms.map (·.1)} else {if els.isSome then "yes" else "no"}")
    let a := arms.foldl (fun a r => walk r.2 a) a
    match els with | some e => walk e a | none => a
  | .prim s o l r, a => walk r (walk l (a.push s!"{at_ s} prim {op o}"))
  | .len s t, a => walk t (a.push s!"{at_ s} length")
  | .get s t i, a => walk i (walk t (a.push s!"{at_ s} get"))
def dump (P : Program) : Array String := Id.run do
  let mut a := #[s!"entry {P.entry}"]
  for c in P.declared do a := a.push s!"declared {c.name}/{c.count}"
  for d in P.defs do
    a := a.push s!"definition {d.name} {d.arity}"
    match d.body with
    | .plain e => a := walk e a
    | .ruled _ => a := a.push "ruled"
  return a
end Dump08
#eval (Dump08.dump LoomE3.ShelfPrime.program).forM IO.println
