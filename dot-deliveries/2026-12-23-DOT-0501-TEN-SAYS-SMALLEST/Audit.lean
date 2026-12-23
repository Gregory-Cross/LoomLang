import LoomE3.Decode
import Shelf10
open LoomE3
open LoomE3.Decode
set_option maxRecDepth 10000
set_option maxHeartbeats 4000000

def loadShelf (text : String) : R Program := do
  let top ← (← read text).members "shelf"
  let program ← (← get "shelf" top "program").members "program"
  let entryName ← (← get "program" program "entry").string "entry"
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n,d) => defDoc n d
  let some idx := defs.findIdx? (·.name == entryName) | bad "entry"
  let pool ← (← (← get "shelf" top "pool").members "pool").mapM fun (r,e) => do return (r,← entry e)
  let (_,values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  let decl ← declarations (← get "shelf" top "declarations")
  let ctx : Ctx := ⟨[option,order,truth]++decl,pool,values,defs,true⟩
  let (resolved, st) ← (defs.mapM (definition ctx)).run {}
  if !st.grounds.isEmpty then bad s!"grounds: {st.grounds}"
  pure ⟨decl, resolved, idx⟩

def main (args : List String) : IO UInt32 := do
  let some p := args.head? | return 2
  match loadShelf (← IO.FS.readFile p) with
  | .error s => IO.println s; return 1
  | .ok r =>
    -- Compare representation strings including all constructor data and sites.
    let expected := reprStr Shelf10.shelf
    let actual := reprStr r
    IO.println s!"Definitions: {r.defs.length}; expected characters {expected.length}; actual {actual.length}"
    if expected==actual then IO.println "MATCH"; return 0
    else IO.println "MISMATCH"; return 1
