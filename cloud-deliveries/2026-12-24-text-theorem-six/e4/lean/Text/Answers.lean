import Text.Real
import Text.Digest
/-
A run and a report, both with exit 0, of one accepted text: the first program of the shelf. So `Starts` leaves room for both, and the language admits both
starts (`LoomE4.Program.enters`): an admitted start can end in a report.
-/
namespace LoomText4
open LoomE4

/-- The first program of the shelf, on 20: the values of its document. -/
def Shelf.start (selection : String × String × Nat) (work : Option Nat) (offered : String := "h") : Start where
  rest := { subject := "6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a", declared := [], linked := true, selection, admissions := [("h", "input")], offered, work, construction := some 1000, reserved := [] }
  pool := fun l => if l = "input" then some (.nat 20) else if l = "two" then some (.nat 2) else none
  schedule := none

/-- What the image finds in each of these starts: is the document in order, and how many grounds are there? -/
def asked (l : Chars) (ss : List Start) : Option (List (Bool × Nat)) :=
  ((guess l).filter fun t => t.plain && t.print = l).map fun t => ss.map fun s => (t.orderly s, t.grounds s)

theorem asked_read {text : String} {l : Chars} {ss : List Start} {a} (h : text.toList = l) (e : asked l ss = some a) :
    ∃ t, read text = some t ∧ (ss.map fun s => (t.orderly s, t.grounds s)) = a := by
  unfold asked at e; subst h
  exact Option.map_eq_some_iff.1 e

set_option maxRecDepth 100000

/-- The document's selection: no ground. One ground each: another place, visit 0, no allowance of work, a handle that isn't admitted. And two at once. -/
theorem Shelf.asked : asked Shelf.text.chars [Shelf.start ("main", "sum", 1) (some 1000), Shelf.start ("main", "total", 1) (some 1000), Shelf.start ("main", "sum", 0) (some 1000),
    Shelf.start ("main", "sum", 1) none, Shelf.start ("main", "sum", 1) (some 1000) "g", Shelf.start ("main", "total", 1) none] =
    some [(true, 0), (true, 1), (true, 1), (true, 1), (true, 1), (true, 2)] := by decide +kernel
theorem Shelf.program (x w h) : ((Shelf.source.program (Shelf.start x w h).pool).admitted && (Shelf.source.program (Shelf.start x w h).pool).screened) = true := by
  have : Shelf.source.program (Shelf.start x w h).pool = ⟨[], [⟨"main", 1, .plain (.prim ⟨"main", "sum"⟩ .add (.loc ⟨"main", "left"⟩ 0) (.lit ⟨"main", "right"⟩ (.nat 2)))⟩], 0⟩ := by
    simp [Shelf.source, Shelf.start, Source.program, Doing.body, Form.expr, Forms.exprs, exprOf]
  rw [this]; decide

/-- The first of them runs: exit 0, the last line closes a run, and the record is that of 20 + 2. The second is reported, with exit 0 too, though the language
admits its program, its input and its plan. -/
theorem Shelf.answers :
    (∀ s, s = Shelf.start ("main", "sum", 1) (some 1000) →
      whole.exit Shelf.text s = 0 ∧ whole.last Shelf.text s = some .projection ∧
        ∃ o, s.offer = some o ∧ whole.record Shelf.text s = some (outcome (Shelf.source.program s.pool) s.schedule o.input o.allowance)) ∧
    (∀ s, s = Shelf.start ("main", "total", 1) (some 1000) →
      whole.exit Shelf.text s = 0 ∧ whole.last Shelf.text s = some .report ∧ ((Shelf.source.program s.pool).admitted && (Shelf.source.program s.pool).screened) = true) := by
  obtain ⟨t, ht, a⟩ := asked_read Shelf.text.toList_eq Shelf.asked
  simp only [List.map_cons, List.map_nil, List.cons.injEq, Prod.mk.injEq, and_true] at a
  constructor
  · rintro s rfl
    have offer : (Shelf.start ("main", "sum", 1) (some 1000)).offer = some ⟨(Shelf.start ("main", "sum", 1) (some 1000)).pool, .nat 20, ⟨1000, 1000⟩, none⟩ := by simp [Start.offer, Start.label, Shelf.start]
    have run := whole_runs Shelf.accepted ht a.1.1 a.1.2 offer (Shelf.program ("main", "sum", 1) (some 1000) "h")
    have right := start_right Shelf.text Shelf.source Shelf.accepted whole whole_starts _ (Shelf.program ("main", "sum", 1) (some 1000) "h") run.1
    exact ⟨run.1, run.2, (right.resolve_left (by rw [run.2]; simp)).2⟩
  · rintro s rfl
    have report := whole_reports ht a.2.1.1 a.2.1.2
    exact ⟨report.1, report.2, Shelf.program ("main", "total", 1) (some 1000) "h"⟩

/-! ## The digest, by the kernel -/

/-- The start as it is written: examples/01-add-and-budget under edition 4's profile (texts/shelf.json). `two` is the value of its literal. -/
def Shelf.written (two : Nat := 2) : Written where
  entry := "main"
  defs := [⟨"main", ["x"], "sum", [("sum", .prim "add" "left" "right"), ("left", .loc "x"), ("right", .lit "two")], none⟩]
  declared := []
  pool := [("two", .natural two), ("input", .natural 3)]
  admissions := [("h", "input")]
  program := "P"
  build := "B"
  admission := "A"
  map := "M"
  descriptors := [("canonical", "K0"), ("hash", "H0"), ("profile", "a4-pair")]

/-- FIPS 180-4 on three letters. -/
example : Sha.digest [97, 98, 99] = c!"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" := by decide +kernel

theorem Shelf.digest : (Shelf.written).digest = some c!"6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a" := by decide +kernel
/-- With 3 for the literal the digest is another one. -/
theorem Shelf.digest_other : (Shelf.written 3).digest ≠ some c!"6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a" := by decide +kernel
theorem Shelf.source_written (n) : (Shelf.written n).source = some Shelf.source := by rfl

theorem Shelf.subject : subjectOf Shelf.text.chars = some c!"6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a" := by decide +kernel
theorem Shelf.carried (n) : carries Shelf.text (Shelf.written n) = decide ((Shelf.written n).digest = some c!"6cd01a85e2f8f52060abc813b9f02b83f3f6248955a6a5a537d93f98ea13f43a") :=
  carries_chars Shelf.text.toList_eq Shelf.subject _

/-- The text belongs to its start. For the same program with another number behind its literal `accepts` says yes too, and `belongs` no. -/
theorem Shelf.belonging : belongs Shelf.text Shelf.written = true := by
  rw [belongs, Shelf.source_written]; simp only [Shelf.accepted, Shelf.carried, Shelf.digest, Bool.true_and, decide_true]
theorem Shelf.not_belonging : (∃ p, (Shelf.written 3).source = some p ∧ accepts Shelf.text p = true) ∧ belongs Shelf.text (Shelf.written 3) = false := by
  refine ⟨⟨_, Shelf.source_written 3, Shelf.accepted⟩, ?_⟩
  rw [belongs, Shelf.source_written]; simp only [Shelf.carried, Shelf.digest_other, Bool.and_false, decide_false]

end LoomText4
