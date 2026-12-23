import Construct

-- Programmatic test only: this is not a proof and uses no native_decide.
def main (args : List String) : IO Unit := do
  let path := args.headD "PARTITIONS.txt"
  let data ← IO.FS.readFile path
  for line in data.splitOn "\n" do
    if line != "" then
      let parts := (line.splitOn ",").filterMap String.toNat?
      let w := Construct.witness parts
      IO.println (reprStr parts ++ "\t" ++ reprStr w)
