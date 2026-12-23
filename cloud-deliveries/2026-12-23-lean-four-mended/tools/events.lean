import LoomE4
/- Every one of the seven operations on small numbers and some large ones, one line each, for page.py. -/
open LoomE4
def name : Row → String
  | .andNatural => "and.natural" | .orNatural => "or.natural" | .xorNatural => "xor.natural" | .shlNatural => "shl.natural"
  | .shrNatural => "shr.natural" | .mulNatural => "mul.natural" | .divmodZero => "divmod.zero" | .divmodShort => "divmod.short"
  | .divmodFunded => "divmod.funded" | _ => "?"
def sweep : Sweep → String
  | .column => "column" | .dividend => "dividend" | .compare => "compare" | .subtract => "subtract" | .remainder => "remainder-emission"
  | .amount => "amount" | .zeroTest => "zero-test" | .copy => "copy"
def list : Option (List Range) → String
  | none => "null" | some [] => "[]"
  | some l => ";".intercalate (l.map fun r => s!"{if r.right then 2 else 1},{r.first},{r.last},{sweep r.sweep}")
def value : Value → String
  | .nat n => toString n | .tuple [.nat q, .nat r] => s!"{q},{r}" | _ => "?"
def ops : List (String × PrimOp) := [("and", .band), ("or", .bor), ("xor", .bxor), ("shl", .shl), ("shr", .shr), ("mul", .mul), ("divmod", .divmod)]
def line (o : String) (op : PrimOp) (x y : Nat) : String :=
  let (q, v) := primEvent op (.nat x) (.nat y)
  let d := digits op x y
  s!"{o} {x} {y} {name q.row} {q.work} {q.cons} {q.lo} {q.hi} {value v} {list d.size} {list d.stage}"
def main : IO Unit := do
  for (o, op) in ops do
    for x in List.range 68 do for y in List.range 68 do IO.println (line o op x y)
    for i in [7, 15, 16, 31, 32, 63, 64, 65, 100, 129] do for j in [1, 2, 7, 9, 16, 63, 64, 65, 128] do
      for x in [2 ^ i - 1, 2 ^ i, 2 ^ i + 1] do for y in [2 ^ j - 1, 2 ^ j, 2 ^ j + 1] do
        if op != .shl || y < 600 then IO.println (line o op x y)
