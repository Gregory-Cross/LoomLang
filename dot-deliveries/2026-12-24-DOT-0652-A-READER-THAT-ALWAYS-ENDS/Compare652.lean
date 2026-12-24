import LoomE4.Decode
open LoomE4 LoomE4.Decode

def showStart : R Start → String
  | .error reason => reprStr ("no-start", reason)
  | .ok s => reprStr (s.program, s.input, s.allowance, s.schedule, s.names)

def showDoc : R Document → String
  | .error reason => reprStr ("document-error", reason)
  | .ok d => reprStr (d.name,d.selection,d.grounds,d.linkedGrounds,d.later,showStart d.start)

-- This serializes the logical reader result, not evaluator raw records or a wire claim.
-- Wrap the repr as a string so embedded whitespace cannot split the rows.
def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "one input file")
  let bytes ← IO.FS.readBinFile file
  let some text := String.fromUTF8? bytes | throw (IO.userError "expected legitimate UTF-8 input")
  let t0 ← IO.monoMsNow
  let xs := text.splitOn "\n"
  for line in xs do
    if !line.isEmpty then
      IO.println (reprStr (showDoc (document line)))
  let t1 ← IO.monoMsNow
  IO.eprintln s!"elapsed_ms={t1-t0}"
