import Construct
/-- Reads lists of numbers, one per line; prints Lean's own values of the delivered definitions.
A line `P a b ..` is a permutation, a line `W a b ..` a list of parts. -/
def main (a : List String) : IO Unit := do
  for l in (← IO.FS.readFile a.head!).splitOn "\n" do
    let q := ((l.splitOn " ").drop 1).filterMap String.toNat?
    if l.startsWith "P" then
      IO.println s!"{Construct.cycleType q} {Construct.inversionNumber q} {Construct.majorIndex q}"
    else if l.startsWith "W" then IO.println s!"{Construct.witness q}"
