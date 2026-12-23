import Proved.Parity
import Proved.TupleSum
import Proved.ParityWrong
/- Writes the two program terms of the theorems out as plain text, one constructor after another, sites included.
The other side is `term` in same_program.py, written without sight of the text's own reader (Decode.lean). -/
open LoomE3

partial def val : Value → String
  | .nat n => s!"{n}"
  | .tuple l => "<" ++ " ".intercalate (l.map val) ++ ">"
  | .case c j v => s!"{c.name}/{c.count}.{j}({val v})"

partial def ex : Expr → String
  | .loc s i => s!"[local {s.definition}.{s.occurrence} {i}]"
  | .lit s v => s!"[literal {s.definition}.{s.occurrence} {val v}]"
  | .letIn s a b => s!"[let {s.definition}.{s.occurrence} {ex a} {ex b}]"
  | .call s f l => s!"[call {s.definition}.{s.occurrence} {f} {" ".intercalate (l.map ex)}]"
  | .tup s l => s!"[tuple {s.definition}.{s.occurrence} {" ".intercalate (l.map ex)}]"
  | .cas s c j e => s!"[case {s.definition}.{s.occurrence} {c.name}/{c.count} {j} {ex e}]"
  | .caseOf s e c arms els => s!"[case_of {s.definition}.{s.occurrence} {ex e} {c.name}/{c.count} " ++
      s!"{" ".intercalate (arms.map fun (j, a) => s!"({j} {ex a})")} else {(els.map ex).getD "-"}]"
  | .prim s o l r => s!"[prim {s.definition}.{s.occurrence} {match o with | .add => "add" | .sub => "sub" | .compare => "compare"} {ex l} {ex r}]"
  | .len s t => s!"[length {s.definition}.{s.occurrence} {ex t}]"
  | .get s t i => s!"[get {s.definition}.{s.occurrence} {ex t} {ex i}]"

def prog (P : Program) : String :=
  s!"declared {P.declared.map (·.name)} entry {P.entry} " ++ " ".intercalate (P.defs.map fun d =>
    s!"({d.name} {d.arity} {match d.body with | .plain e => ex e | .ruled _ => "rules"})")

def main (args : List String) : IO Unit := do
  IO.println (prog Parity.program)
  IO.println (prog TupleSum.program)
  if args.contains "wrong" then IO.println (prog ParityWrong.wrongStep)
