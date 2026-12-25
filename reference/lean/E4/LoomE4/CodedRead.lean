import LoomE4.CodedFile
/-
The reader itself, run by Lean's kernel on one file. That the file is read at all, with no ground against it, is then a theorem too. It works for small documents: the
reader looks sites up by their names as strings, and that costs the kernel some thousandths of a second for each comparison.
-/
namespace LoomE4.Written.Coded
open Lean Elab Command Meta

-- `documentOf` is what `document` does after `read`: the same term, taken out of its definition, not a copy of the text.
run_cmd liftTermElabM do
  let some v := (← getConstInfo ``Decode.document).value? | throwError "no definition"
  let f := v.bindingBody!.appArg!
  if f.hasLooseBVars then throwError "the rest depends on the text"
  let type ← mkArrow (.const ``Decode.J []) (← mkAppM ``Decode.R #[.const ``Decode.Document []])
  addDecl <| .defnDecl { name := `LoomE4.Written.Coded.documentOf, levelParams := [], type, value := f, hints := .abbrev, safety := .safe }

theorem document_of (text : String) : Decode.document text = Decode.read text >>= documentOf := rfl

/-- What matters of the reader's answer: the grounds, and the start. -/
def answer : Decode.R Decode.Document → Option (List String × Option (Program × Value × Pair × Schedule))
  | .ok d => some (d.grounds, match d.start with | .ok a => some (a.program, a.input, a.allowance, a.schedule) | .error _ => none)
  | .error _ => none

/-- THEOREM. If the kernel has run the reader on the tree of a file, the reader hands over this start for the file. -/
theorem admits {k : K} {p : Piece} {s : Start} (bytes : k.piece = p) (small : Nat.ble p.size 8000000 = true) (good : k.good 64 = true)
    (h : answer (documentOf k.dec) = some ([], some (s.program, s.input, s.allowance, s.schedule))) : ∃ a, Admits p.bytes a ∧ Written.start a = s := by
  obtain ⟨text, ht, hr⟩ := (file_iff _ _).1 (bytes ▸ file_right good)
  unfold answer at h
  split at h
  · rename_i d hd
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨hg, h⟩ := h
    split at h
    · rename_i a ha
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨h0, h1, h2, h3⟩ := h
      refine ⟨a, ⟨d, ?_, hg, ha⟩, ?_⟩
      · have hu : String.fromUTF8? text.toUTF8 = some text := by
          unfold String.fromUTF8?
          rw [dite_eq_left_of_eq_true]
          · rfl
          · exact eq_true text.isValidUTF8
        have hn : ¬ 8000000 < p.bytes.size := by rw [Piece.bytes_size]; exact Nat.not_lt.2 (Nat.le_of_ble_eq_true small)
        unfold Decode.documentOfBytes
        rw [ite_eq_right hn, ← ht, hu]
        show Decode.document text = _
        rw [document_of, hr]; exact hd
      · unfold Written.start; rw [h0, h1, h2, h3]
    · cases h
  · cases h

/-- THEOREM. Such a file has a run, and it is that of the start: exactly one, since nothing is left open. -/
theorem runs_as {bytes : ByteArray} {s : Start} (h : ∃ a, Admits bytes a ∧ Written.start a = s) (o : Outcome) :
    FileRuns bytes o ↔ Runs s.program s.schedule s.input s.allowance o := by
  obtain ⟨a, ha, rfl⟩ := h
  exact ⟨fun hr => run_of_file (right ha) hr, fun hr => ⟨a, ha, hr⟩⟩

end LoomE4.Written.Coded
