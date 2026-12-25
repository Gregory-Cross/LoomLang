import Graph692Candidate
import LoomE4.Decode
open LoomE4
def main : IO Unit := do
 for n in (List.range 10) do
  let j:=n+1
  let name := if j<10 then s!"p0{j}" else s!"p{j}"
  let raw ← IO.FS.readFile s!"panel/starts/{name}.json"
  match LoomE4.Decode.document raw with
  | .error _ => throw (IO.userError s!"{name}: document rejected (no native run)")
  | .ok doc =>
    if !doc.grounds.isEmpty then throw (IO.userError s!"{name}: pre-entry grounds")
    match doc.start with
    | .error _ => throw (IO.userError s!"{name}: start rejected")
    | .ok st =>
      if reprStr st.program = reprStr Poly692Candidate.program then
        IO.println s!"{name}: actual E4 reader and resolved program Repr agree ({(reprStr st.program).utf8ByteSize} bytes)"
      else throw (IO.userError s!"{name}: resolved program differs")
