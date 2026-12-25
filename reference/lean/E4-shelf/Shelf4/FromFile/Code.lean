import LoomE4.CodedFile
import Shelf4.Carry
import Shelf.Code.Proved
/-
From the bytes of a file to what its page claims, for program 13 of the shelf. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded BothEditions

/-! ## 13: the least distance of a binary code -/

coded_program p13 "../../../examples/13-code-distance/program.json"
coded_file f13 "starts/13-code-distance.json"

/-- What the kernel reads out of the shelf's file. It is the same program whether the document asks for the profile of edition 4 (`later`) or for one of edition 3. -/
theorem program13 : ∀ later, program p13.program p13.declarations p13.pool later = some LoomE3.ShelfCode.program.on4
  | false => by kernel
  | true => by kernel

/-- For every file that carries program 13: if a run of it returns `code.0(⟨⟩)`, the file's input has n, G and d, and d is the least distance of the code with the rows G. -/
theorem code_any {bytes : ByteArray} {t : Decode.J} (ht : File bytes t) {later : Bool} (c : Carries t p13.program p13.declarations p13.pool later) {o : Outcome} (h : FileRuns bytes o)
    (yes : o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) :
    ∃ s n G d w l, FileSays bytes s ∧ lower s.input = LoomE3.ShelfCode.question n G d w l ∧ (∀ r ∈ G, LoomE3.ShelfCode.Binary n r) ∧ LoomE3.ShelfCode.Least n G d := by
  obtain ⟨s, hs, _, hr⟩ := run_of_carrier ht c (program13 later) h
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back hr yes
  obtain ⟨n, G, d, w, l, e, claim⟩ := LoomE3.ShelfCode.distanceRun _ _ _ _ hr hy
  exact ⟨s, n, G, d, w, l, hs, e, claim⟩

theorem says13 : FileSays f13.bytes ⟨LoomE3.ShelfCode.program.on4, f13.input, f13.allowance, none⟩ :=
  file_said (k := f13.tree) (docPool := f13.docPool) (program13 false) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel)

def digit : LoomE3.Value → Nat
  | .nat b => b
  | _ => 0
def digits : LoomE3.Value → List Nat
  | .tuple bs => bs.map digit
  | _ => []
/-- n, G and d at the front of a question. -/
def front13 : LoomE3.Value → Nat × List (List Nat) × Nat
  | .tuple (.nat n :: .tuple G :: .nat d :: _) => (n, G.map digits, d)
  | _ => (0, [], 0)
theorem front13_question (n G d w l) : front13 (LoomE3.ShelfCode.question n G d w l) = (n, G, d) := by
  have h : ∀ r : List Nat, digits (LoomE3.row r) = r := fun r => by
    show (r.map LoomE3.Value.nat).map digit = r
    rw [List.map_map]; exact List.map_id _
  show (n, (G.map LoomE3.row).map digits, d) = _
  rw [List.map_map, show digits ∘ LoomE3.row = id from funext h, List.map_id]

/-- If a run of this file returns `code.0(⟨⟩)`, then 3 is the least distance of the code with the one row 111. -/
theorem code_file {o : Outcome} (h : FileRuns f13.bytes o) (yes : o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) : LoomE3.ShelfCode.Least 3 [[1, 1, 1]] 3 := by
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back (run_of_file says13 h) yes
  obtain ⟨n, G, d, w, l, e, _, claim⟩ := LoomE3.ShelfCode.distanceRun _ _ _ _ hr hy
  have this : front13 (lower f13.input) = (3, [[1, 1, 1]], 3) := by rfl
  rw [show lower f13.input = _ from e, front13_question] at this
  simp only [Prod.mk.injEq] at this
  obtain ⟨rfl, rfl, rfl⟩ := this
  exact claim

end LoomE4.FromFile
