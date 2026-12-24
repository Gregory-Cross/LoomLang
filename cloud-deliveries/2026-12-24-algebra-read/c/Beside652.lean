import LoomE4.Decode
open LoomE4 LoomE4.Decode
/- Reads frames "LENGTH LF bytes LF" and prints for each one line: everything the reader found out.
Second argument `short`: only the kind of the outcome and the text of a refusal (for documents that are too deep to print). -/
def one (short : Bool) : R Document → String
  | .error e => "refused " ++ reprStr e
  | .ok d => if short then
      s!"document {d.grounds.length} {d.linkedGrounds.length} " ++ (match d.start with | .error e => "no start " ++ reprStr e | .ok s => s!"start {s.program.defs.length}")
    else "document " ++ reprStr (d.name, d.selection, d.grounds, d.linkedGrounds, d.later) ++ (match d.start with
      | .error e => " no start " ++ reprStr e
      | .ok s => " start " ++ reprStr (s.program, s.input, s.allowance, s.schedule, s.names))
partial def frames (b : ByteArray) (i : Nat) (acc : Array ByteArray) : Array ByteArray := Id.run do
  let mut i := i
  let mut acc := acc
  while i < b.size do
    let mut n := 0
    while b.get! i != 10 do
      n := 10 * n + (b.get! i).toNat - 48
      i := i + 1
    acc := acc.push (b.extract (i + 1) (i + 1 + n))
    i := i + 1 + n + 1
  return acc
def main (args : List String) : IO Unit := do
  let short := args.contains "short"
  let out ← IO.getStdout
  for f in frames (← IO.FS.readBinFile args.head!) 0 #[] do
    let t ← IO.monoNanosNow
    let r := documentOfBytes f
    let s := one short r
    out.putStrLn ((s.replace "\n" " ") ++ "")
    out.flush
    let u ← IO.monoNanosNow
    IO.eprintln s!"{u - t}"
