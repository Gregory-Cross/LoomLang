import LoomE4.Decode
import SOSProgram662
import Lean.Elab.Command
namespace LoomE4
open LoomE4.Decode
namespace BindSOS662
set_option maxRecDepth 40000
set_option maxHeartbeats 15000000
def loadShelf (text : String) : R Program := do
  let top ← (← read text).members "shelf"
  let program ← (← get "shelf" top "program").members "program"
  let entryName ← (← get "program" program "entry").string "entry"
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n,d) => defDoc n d
  let some idx := defs.findIdx? (·.name == entryName) | bad "entry"
  let pool ← (← (← get "shelf" top "pool").members "pool").mapM fun (r,e) => do return (r,← entry e)
  let (_,values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  let decl ← declarations (← get "shelf" top "declarations")
  let ctx : Ctx := ⟨[option,order,truth]++decl,pool,values,defs,true,true⟩
  let (resolved, st) ← (defs.mapM (definition ctx)).run {}
  if !st.grounds.isEmpty then bad s!"grounds: {st.grounds}"
  pure ⟨decl, resolved, idx⟩
end BindSOS662
end LoomE4
open Lean Elab Command LoomE4
run_cmd do
 let p ← match LoomE4.BindSOS662.loadShelf (← IO.FS.readFile "program.json") with
  | .ok p => pure p
  | .error e => throwError "graph parse failed: {e}"
 unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram LoomE4.SOS662.program).pretty) do throwError "graph differs"
 logInfo m!"exact complete graph agrees: {p.defs.length} definitions"
