import Lean.Elab.Command
import UsePrograms
import LoomE4.Decode
import Shelf.Pell.ShelfAudit
/- Are the definitions of the theorems those that drawer.py writes? The reader is that of E4-shelf/checks/Audit.lean. Run with the folder of the documents in DOCS. -/
open Lean Elab Command LoomE4 LoomE4.Drawer613
open LoomE4.Decode in
/-- Reads a file of the shelf with the operations of edition 4. -/
def loadShelf (text : String) : R LoomE4.Program := do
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
  let dir := (← IO.getEnv "DOCS").getD "."
  let read (n : String) : CommandElabM LoomE4.Program := do
    match loadShelf (← IO.FS.readFile s!"{dir}/{n}.json") with
    | .ok p => pure p
    | .error e => throwError "{n}: {e}"
  let text (d : LoomE4.Def) := (@repr _ LoomE4.instReprDef d).pretty
  let p ← read "twenty"
  let mut n : Nat := 0
  for (k, d) in ([(1, def_eq), (3, def_lt), (5, def_le), (7, def_min), (9, def_max), (11, def_mul), (13, def_quotient), (15, def_remainder), (17, def_bit), (19, def_mask)] : List (Nat × (String → Def))) do
    for i in [k, k + 1] do
      let some e := p.defs[i]? | throwError "no definition {i}"
      unless e.name.length > 1 && text e = text (d e.name) do throwError "definition {i}, {e.name}, is another"
      n := n + 1
  logInfo m!"{n} definitions as in the theorems, at places 1 to {n}"
  for (name, q) in [("with", with_), ("without", without_), ("plain", plain_)] do
    unless (@repr _ LoomE4.instReprProgram (← read name)).pretty = (@repr _ LoomE4.instReprProgram q).pretty do throwError "{name} is another program"
  logInfo m!"the three programs as in Use.lean"
