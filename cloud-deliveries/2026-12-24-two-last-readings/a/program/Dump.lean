import Shelf
/- The programs of the theorems, printed in the form of read.py. The second reader's own printer. -/
open LoomE3
partial def val : Value → String
  | .nat n => s!"{n}"
  | .tuple vs => "<" ++ ",".intercalate (vs.map val) ++ ">"
  | .case c j v => s!"{c.name}/{c.count}.{j}({val v})"
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare"
partial def go (d : Nat) (e : Expr) : List String :=
  let at' (s : Site) := s!"{d} {s.definition}.{s.occurrence} "
  let r := go (d + 1)
  match e with
  | .loc s i => [at' s ++ s!"local {i}"]
  | .lit s v => [at' s ++ s!"literal {val v}"]
  | .letIn s a b => (at' s ++ "let") :: r a ++ r b
  | .call s f es => (at' s ++ s!"call {f} {es.length}") :: es.flatMap r
  | .tup s es => (at' s ++ s!"tuple {es.length}") :: es.flatMap r
  | .cas s c j e => (at' s ++ s!"case {c.name}/{c.count}.{j}") :: r e
  | .prim s o a b => (at' s ++ s!"prim {op o}") :: r a ++ r b
  | .len s t => (at' s ++ "length") :: r t
  | .get s t i => (at' s ++ "get") :: r t ++ r i
  | .caseOf s e c arms els => (at' s ++ s!"case_of {c.name}/{c.count} {arms.map (·.1)} {if els.isNone then "no else" else "else"}") ::
      r e ++ arms.flatMap (fun a => r a.2) ++ (els.map r).getD []
def dump (P : Program) : String :=
  let ds := P.defs.flatMap fun d => s!"def {d.name} {d.arity}" :: (match d.body with | .plain e => go 1 e | .ruled _ => ["RULED"])
  let c := ", ".intercalate (P.declared.map fun c => s!"'{c.name}/{c.count}'")
  "\n".intercalate (s!"declared [{c}]" :: s!"entry {P.entry}" :: ds) ++ "\n"
#eval IO.FS.writeFile "/tmp/dump08.txt" (dump ShelfPrime.program)
#eval IO.FS.writeFile "/tmp/dump06.txt" (dump ShelfDouble.program)
