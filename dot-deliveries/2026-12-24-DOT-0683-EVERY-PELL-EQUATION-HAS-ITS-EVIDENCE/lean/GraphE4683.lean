import Lean.Elab.Command
import LoomE4.Decode
import Shelf4.Pell.Program
open LoomE4 Lean Elab Command
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000
-- Exact reader from bound draft E4 audit (specialized to this one graph).
open LoomE4.Decode in
def loadShelf683 (text : String) : R LoomE4.Program := do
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
run_cmd do
  let p ← match loadShelf683 (← IO.FS.readFile "GraphE4.json") with
    | .ok p => pure p
    | .error e => throwError "E4 graph can't be read: {e}"
  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram LoomE4.PellGenerated.program).pretty) do throwError "different E4 graph"
  logInfo m!"PASS complete decoded E4 program representation: {p.defs.length} definitions"
