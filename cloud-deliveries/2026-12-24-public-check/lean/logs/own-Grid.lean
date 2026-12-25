import LoomE4
open LoomE4
/- own grid: the Lean table for all x, y below N, printed for an independent calculation -/
def nm : Row → String := fun r => (repr r).pretty
def ops : List (String × PrimOp) := [("mul",.mul),("divmod",.divmod),("shl",.shl),("shr",.shr),("and",.band),("or",.bor),("xor",.bxor)]
def val : Value → String | .nat n => toString n | .tuple [.nat a, .nat b] => s!"{a}/{b}" | _ => "?"
def rng (l : Option (List Range)) : String := match l with | none => "-" | some l => "[" ++ String.intercalate " " (l.map fun r => s!"{if r.right then 2 else 1}:{r.first}:{r.last}:{((repr r.sweep).pretty.splitOn ".").getLast!}") ++ "]"
def main : IO Unit := do
  let out ← IO.getStdout
  for x in [0:70] do for y in [0:70] do for (o, p) in ops do
    let (q, v) := primEvent p (.nat x) (.nat y)
    let d := digits p x y
    out.putStrLn s!"{o}\t{x}\t{y}\t{((nm q.row).splitOn ".").getLast!}\t{q.work}\t{q.cons}\t{q.lo}\t{q.hi}\t{if o == "shl" then "" else val v}\t{if o == "shl" then "" else ""}{rng d.size}\t{rng d.stage}"
  -- schedules
  for a in [1:9] do for b in [1:a+1] do
    out.putStrLn s!"sched\t{a}\t{b}\t{(LongDivision.schedule a b).length}"
