import ShelfData666
import ShelfPart661
import LoomE4.Total
namespace LoomE4.Shelf666
open LoomE4.Decode LoomE4.Shelf661
set_option maxHeartbeats 5000000
-- Actual admitted byte document, actual fragment read from generated J,
-- exact graph representation comparison, exact logical run.
def execShelf666 (j:J)(b:ByteArray):R (Bool×Bool×Bool×Option (Nat×Pair)):=do
  let sf←sourceFragment661 j
  let (defs,post)←defsResult661 sf
  let doc←documentOfBytes b
  if !doc.grounds.isEmpty then bad "not admitted"
  let st←doc.start
  let some text:=String.fromUTF8? b | bad "UTF8"
  let raw←read text
  let sameSource:=raw==j
  let sameProgram:=reprStr st.program==reprStr (Program.mk [] defs sf.e)
  let sameInput:=reprStr st.input==reprStr sf.input && reprStr st.allowance==reprStr sf.grant && reprStr st.schedule==reprStr (none : Schedule)
  let sameGrounds:=post.grounds==doc.grounds
  let run:=runFor st.program st.schedule 1000 (LoomE4.start st.input st.allowance)
  let r:=match run with
    | some o=>match o.result with
      | .returned (.nat n)=>some (n,total o.trace)
      | _=>none
    | none=>none
  return (sameSource,sameProgram && sameInput,sameGrounds,r)
#eval execShelf666 raw1 bytes1
#eval execShelf666 raw2 bytes2
#eval execShelf666 raw3 bytes3
#eval execShelf666 raw4 bytes4
#eval execShelf666 raw5 bytes5
#eval execShelf666 raw6 bytes6
#eval execShelf666 raw7 bytes7
#eval execShelf666 raw8 bytes8
end LoomE4.Shelf666
