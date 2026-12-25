import Text.Answers
import LoomE4.CodedRead
import LoomE4.Reorder
/-
From the bytes of a document to the record of a C text, by what Begins.lean says of whole starts: `joined` for every document and every accepted
text, `Doc.joined` for one document, whose program the kernel compares.
-/
set_option maxRecDepth 100000
namespace LoomText4
open LoomE4 LoomE4.Written LoomE4.Written.Coded

/-- What an image is given, in the words of the rules for documents: the program of the text with the start's own values, its input, its allowance and its plan. -/
def Start.said (p : Source) (s : LoomText4.Start) (o : Offer) : Written.Start := ⟨p.program s.pool, o.input, o.allowance, s.schedule⟩

/-- **The two theorems joined, for every document.** The bytes are a document that edition 4's reader admits; the text is accepted for the program p; and what the image is
given is what the document says (`same`: this is the place where the two theorems meet). Then, if the exit is 0, the last line is a report, or it closes a run; and in the second
case the record is that of the one run that these bytes have. -/
theorem joined (text : String) (p : Source) (ok : accepts text p = true) (C : Computer) (A : Starts C) (s : LoomText4.Start) (bytes : ByteArray) (a : Decode.Start)
    (takes : Admits bytes a) (program : ((p.program s.pool).admitted && (p.program s.pool).screened) = true)
    (same : ∀ o, s.offer = some o → FileSays bytes (s.said p o)) (done : C.exit text s = 0) :
    C.last text s = some .report ∨ C.last text s = some .projection ∧ ∃ r, C.record text s = some r ∧ FileRuns bytes r ∧ ∀ r', FileRuns bytes r' → r' = r := by
  refine (start_right text p ok C A s program done).imp id fun ⟨last, o, offer, record⟩ => ⟨last, _, record, ?_⟩
  have e : ∃ a, Admits bytes a ∧ Written.start a = s.said p o := ⟨a, takes, ((exactly takes _).1 (same o offer)).symm⟩
  exact ⟨(runs_as e _).2 (runs_iff.2 rfl), fun r' h => (runs_iff.1 ((runs_as e _).1 h)).symm⟩

/-- **The same if the document has its definitions in another order than the text**, which numbers the entry first and the others by name. `π` renumbers them.
The record is that of the document's run; only a failure names its definition by its number. -/
theorem joined_reordered (text : String) (p : Source) (ok : accepts text p = true) (C : Computer) (A : Starts C) (s : LoomText4.Start) (bytes : ByteArray) (a : Decode.Start)
    (takes : Admits bytes a) (program : ((p.program s.pool).admitted && (p.program s.pool).screened) = true) (π : Nat → Nat) (d : Written.Start) (says : FileSays bytes d)
    (order : Reorder.Reordered π d.program (p.program s.pool)) (same : ∀ o, s.offer = some o → d.input = o.input ∧ d.allowance = o.allowance ∧ d.schedule = s.schedule)
    (done : C.exit text s = 0) :
    C.last text s = some .report ∨ C.last text s = some .projection ∧ ∃ r, FileRuns bytes r ∧ C.record text s = some (Reorder.outcome π r) := by
  refine (start_right text p ok C A s program done).imp id fun ⟨last, o, offer, record⟩ => ⟨last, ?_⟩
  obtain ⟨h1, h2, h3⟩ := same o offer
  have run : Runs (p.program s.pool) d.schedule d.input d.allowance (outcome (p.program s.pool) s.schedule o.input o.allowance) := by rw [h1, h2, h3]; exact runs_iff.2 rfl
  obtain ⟨r, hr, e⟩ := Reorder.runs_back π order run
  exact ⟨r, (runs_as ⟨a, takes, ((exactly takes _).1 says).symm⟩ _).2 hr, by rw [record, e]⟩

coded_file Doc "texts/shelf-bare.json"

/-- The start that an image is given for this document, with any observer, selection and labels. -/
def Doc.start (x : Rest) : LoomText4.Start where
  rest := { x with subject := "6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a", admissions := [("h", "input")], offered := "h", work := some 32, construction := some 3 }
  pool := fun l => if l = "two" then some (.nat 2) else if l = "input" then some (.nat 3) else none
  schedule := none

theorem Doc.program (x : Rest) : Shelf.source.program (Doc.start x).pool = ⟨[], [⟨"main", 1, .plain (.prim ⟨"main", "sum"⟩ .add (.loc ⟨"main", "left"⟩ 0) (.lit ⟨"main", "right"⟩ (.nat 2)))⟩], 0⟩ := by
  simp [Shelf.source, Doc.start, Source.program, Doing.body, Form.expr, Forms.exprs, exprOf]

/-- The reader takes the document, and this is what it says. -/
theorem Doc.admits : ∃ a, Admits Doc.bytes a ∧ Written.start a = ⟨⟨[], [⟨"main", 1, .plain (.prim ⟨"main", "sum"⟩ .add (.loc ⟨"main", "left"⟩ 0) (.lit ⟨"main", "right"⟩ (.nat 2)))⟩], 0⟩, .nat 3, ⟨32, 3⟩, none⟩ :=
  Coded.admits (k := Doc.tree) (by kernel) (by kernel) (by kernel)

/-- **For one document nothing stands between.** A computer that has the suppositions runs this text on the start of these bytes. If the exit is 0, the last line is a report, or it
closes a run and the record is that of the one run that these bytes have. And the text carries the digest of this document's subject. -/
theorem Doc.joined (C : Computer) (A : Starts C) (x : Rest) (done : C.exit Shelf.text (Doc.start x) = 0) :
    C.last Shelf.text (Doc.start x) = some .report ∨ C.last Shelf.text (Doc.start x) = some .projection ∧
      ∃ r, C.record Shelf.text (Doc.start x) = some r ∧ FileRuns Doc.bytes r ∧ ∀ r', FileRuns Doc.bytes r' → r' = r := by
  obtain ⟨a, takes, says⟩ := Doc.admits
  refine LoomText4.joined _ _ Shelf.accepted C A _ _ a takes (by rw [Doc.program]; decide) (fun o h => (exactly takes _).2 ?_) done
  have : o = ⟨(Doc.start x).pool, .nat 3, ⟨32, 3⟩, none⟩ := by
    have e : (Doc.start x).offer = some ⟨(Doc.start x).pool, .nat 3, ⟨32, 3⟩, none⟩ := by simp [Start.offer, Start.label, Doc.start]
    rw [e] at h; exact (Option.some.inj h).symm
  subst this
  rw [Start.said, Doc.program, says]; rfl

end LoomText4
