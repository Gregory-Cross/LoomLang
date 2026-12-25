import Text.FromFile
set_option maxRecDepth 100000
namespace LoomText4
open LoomE4
/-- What the document says besides: its selection; no declarations, no reserved labels. -/
def Doc.rest (linked : Bool) : Rest := ⟨"", [], linked, ("main", "sum", 1), [], "", none, none, []⟩
theorem Doc.asked : asked Shelf.text.chars [Doc.start (Doc.rest false), Doc.start (Doc.rest true)] = some [(true, 0), (true, 0)] := by decide +kernel
/-- `Doc.joined` speaks of something: with a computer that has the suppositions this start has exit 0 and closes a run. A wrong digest or handle in `Doc.start` stops here. -/
theorem Doc.happens (linked : Bool) : whole.exit Shelf.text (Doc.start (Doc.rest linked)) = 0 ∧ whole.last Shelf.text (Doc.start (Doc.rest linked)) = some .projection := by
  obtain ⟨t, ht, a⟩ := asked_read Shelf.text.toList_eq Doc.asked
  simp only [List.map_cons, List.map_nil, List.cons.injEq, Prod.mk.injEq, and_true] at a
  have offer : (Doc.start (Doc.rest linked)).offer = some ⟨(Doc.start (Doc.rest linked)).pool, .nat 3, ⟨32, 3⟩, none⟩ := by simp [Start.offer, Start.label, Doc.start]
  exact whole_runs Shelf.accepted ht (by cases linked; exact a.1.1; exact a.2.1) (by cases linked; exact a.1.2; exact a.2.2) offer (by rw [Doc.program]; decide)
#print axioms Doc.happens
end LoomText4
