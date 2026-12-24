import Lean.Elab.Command
import Extra3
import Shelf.Planar.Proved
import Shelf.Pell.ShelfAudit
open LoomE3 Lean Elab Command
namespace Use640
open LoomE3.Choices640
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def swap (s:String):String := if s="planar" then "long-planar-label" else if s="long-planar-label" then "planar" else s
theorem swap_twice (s:String):swap (swap s)=s := by
 by_cases h:s="planar" <;> by_cases k:s="long-planar-label" <;> simp_all [swap]
def ren : Rename := ⟨swap,fun h=>by simpa only [swap_twice] using congrArg swap h,rfl,rfl,rfl⟩

-- Same previously proved mathematical claim, now for the renamed yes.
theorem rotationRunRenamed (σ:Schedule)(v:Value)(k:Pair)(o:Outcome)
  (h:Runs (program ren ShelfPlanar.program) σ (val ren v) k o)
  (hy:o.result=.returned (.case ⟨"long-planar-label",3⟩ 0 .empty)):
  ∃ n E R D F A, v=ShelfPlanar.question n E R D F A ∧
    (∀ e∈E,e.1<n ∧ e.2<n) ∧ ShelfPlanar.EulerTwo n E R := by
  have hey:o.result=.returned (val ren ShelfPlanar.yes):=hy
  obtain ⟨p,hp,hpYes,_⟩:=answer_back ren h hey
  exact ShelfPlanar.rotationRun σ v k p hp hpYes

-- Reuse the old exact paid example, without proving it again.
theorem triangleRenamed :
 ∃ o,Runs (program ren ShelfPlanar.program) none
   (val ren (ShelfPlanar.triangle [[0,2,4],[1,5,3]])) ⟨11210,694⟩ o ∧
   o.result=.returned (.case ⟨"long-planar-label",3⟩ 0 .empty) ∧ total o.trace=⟨11210,694⟩ := by
 obtain ⟨p,hp,_,he,_⟩:=ShelfPlanar.returnsTriangle ⟨11210,694⟩
 have paid:=he ⟨Nat.le_refl _,Nat.le_refl _⟩
 refine ⟨outcome ren p,runs_rename ren hp,?_⟩
 rw [show (outcome ren p).result=ending ren p.result from rfl, paid.1]
 exact ⟨rfl,paid.2.1⟩

#print axioms rotationRunRenamed
#print axioms triangleRenamed

-- Run the bound shelf document reader on exact original bytes and renamed copy.
run_cmd do
 let before ← match Shelf10.loadShelf (← IO.FS.readFile "docs/planar-before.json") with
  | .ok p=>pure p
  | .error e=>throwError "old shelf document refused: {e}"
 let after ← match Shelf10.loadShelf (← IO.FS.readFile "docs/planar-after.json") with
  | .ok p=>pure p
  | .error e=>throwError "new shelf document refused: {e}"
 unless decide (reprStr before = reprStr ShelfPlanar.program) do throwError "old program differs"
 unless decide (reprStr after = reprStr (program ren before)) do throwError "new program differs"
 logInfo "old/renamed shelf reader graphs match exactly"

-- Actual full decoder, on two synthetic complete documents each.
run_cmd do
 for kind in ["analysis","rules"] do
  let oldDoc ← match Decode.document (← IO.FS.readFile s!"docs/{kind}-before.json") with
   | .ok d=>pure d
   | .error e=>throwError "old document refused: {e}"
  let newDoc ← match Decode.document (← IO.FS.readFile s!"docs/{kind}-after.json") with
   | .ok d=>pure d
   | .error e=>throwError "new document refused: {e}"
  unless oldDoc.grounds.isEmpty && newDoc.grounds.isEmpty && oldDoc.linkedGrounds.isEmpty && newDoc.linkedGrounds.isEmpty do
   throwError "pre-entry grounds"
  let old ← match oldDoc.start with
   | .ok s=>pure s
   | .error e=>throwError "old start refused: {e}"
  let new ← match newDoc.start with
   | .ok s=>pure s
   | .error e=>throwError "new start refused: {e}"
  unless decide (reprStr new.program = reprStr (program ren old.program) ∧
    reprStr new.input = reprStr (val ren old.input) ∧ new.allowance=old.allowance ∧ new.schedule=old.schedule) do
   throwError "decoded starts do not have the predicted relation"
  logInfo s!"full document decoder matched: {kind}"
end Use640
