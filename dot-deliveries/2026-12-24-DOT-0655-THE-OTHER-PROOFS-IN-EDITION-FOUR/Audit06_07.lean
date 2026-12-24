import Lean.Elab.Command
import LoomE4.Decode
import Carried.Double
import Carried.Difference
open Lean Elab Command LoomE4
namespace Reader
open LoomE4.Decode
/-- Reads a file of the shelf. It stands here once more, not only in Shelf/Pell/ShelfAudit.lean, where a proof file could be it. -/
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
end Reader

def same (file : String) (wanted : LoomE4.Program) : CommandElabM Unit := do
  let p ← match Reader.loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  -- The instances are named, and `=` is no `==`, so that none of this folder can stand in for them.
  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: {file} is that of the theorems, {p.defs.length} definitions"

run_cmd do
  same "06-check-a-double" ShelfDouble.program
  same "07-exact-difference" ShelfDifference.program
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let root := env.header.moduleNames[i.toNat]!.getRoot
    if root == `Carried || root == `LoomE4 || root == `Shelf4 then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if info matches .thmInfo _ then count := count + 1
  logInfo m!"axioms: {count} theorems, no extra axiom"
#print axioms ShelfDouble.answerRun
#print axioms ShelfDouble.whole
#print axioms ShelfDifference.everyRun
#print axioms ShelfDifference.whole
