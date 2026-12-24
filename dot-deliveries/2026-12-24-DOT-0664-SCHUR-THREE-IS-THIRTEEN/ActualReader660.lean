import RupGraph660
import LoomE4.Decode
open LoomE4

def main : IO Unit := do
 let raw ← IO.FS.readFile "ReaderStart660.json"
 match LoomE4.Decode.document raw with
 | .error e => throw (IO.userError e)
 | .ok doc =>
   if !doc.grounds.isEmpty then throw (IO.userError "pre-entry grounds")
   match doc.start with
   | .error e => throw (IO.userError e)
   | .ok st =>
     if reprStr st.program = reprStr RupGraph660.program then
      IO.println s!"Actual E4 reader and resolved complete program Repr agree ({(reprStr st.program).utf8ByteSize} bytes)."
     else throw (IO.userError "resolved program differs")
