import LoomE3.Decode
import Shelf.Pell.Shelf10

namespace LoomE3
open LoomE3
open LoomE3.Decode
set_option maxRecDepth 10000
set_option maxHeartbeats 4000000

namespace Shelf10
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


end Shelf10

end LoomE3
