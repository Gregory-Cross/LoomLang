import Text.Model
/-
Three texts, as the emitter wrote them (texts/*.c.txt), and what the theorem says of each. `accepts` is computed by the kernel.
-/
namespace LoomText
open LoomE3

text_file Sum.text "../texts/sum.c.txt"
text_file Nested.text "../texts/nested.c.txt"
text_file Deep.text "../texts/deep.c.txt"

/-- d(x) = x + 2 -/
def Sum.source : Source := ⟨"d", "x", .prim "r" .add (.input "a") (.lit "b" "two")⟩

/-- main(n) = (n + 2) - (3 - n) -/
def Nested.source : Source := ⟨"main", "n",
  .prim "root" .sub (.prim "left" .add (.input "a") (.lit "b" "two")) (.prim "right" .sub (.lit "c" "three") (.input "e"))⟩

/-- f(x) = compare(((x + x) + 7) + x, 100 - (x + 1)) -/
def Deep.source : Source := ⟨"f", "x",
  .prim "s0" .compare
    (.prim "s1" .add (.prim "s2" .add (.prim "s3" .add (.input "s31") (.input "s32")) (.lit "s4" "seven")) (.input "s5"))
    (.prim "s6" .sub (.lit "s7" "hundred") (.prim "s8" .add (.input "s81") (.lit "s82" "one")))⟩

/-- `accepts` on a list of characters. -/
def acceptsChars (l : Chars) (p : Source) : Bool :=
  match (guess l).filter fun t => t.plain && t.print = l with
  | some t => t = p.tree t.subject t.written && t.sound && t.writtenRight
  | none => false

theorem accepts_chars {text : String} {l : Chars} (h : text.toList = l) (p : Source) : accepts text p = acceptsChars l p := by
  unfold accepts acceptsChars read; rw [h]; rfl

set_option maxRecDepth 100000

theorem Sum.accepted : accepts Sum.text Sum.source = true := by
  rw [accepts_chars Sum.text.toList_eq]; decide +kernel
theorem Nested.accepted : accepts Nested.text Nested.source = true := by
  rw [accepts_chars Nested.text.toList_eq]; decide +kernel
theorem Deep.accepted : accepts Deep.text Deep.source = true := by
  rw [accepts_chars Deep.text.toList_eq]; decide +kernel

/-- What is said of a text and its program: whatever computer satisfies the suppositions, for every offer that it takes and that has the
program's literals, exit 0 means that the record is the run's, and without a limit of the computer the exit is 0. -/
def Right (text : String) (p : Source) : Prop :=
  ∀ M : Machine, Assumed M → ∀ o : Offer, p.body.Has o.pool → M.taken text o →
    (M.exit text o = 0 → M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧
    ((M.view (M.run text o).1).limit = false → M.exit text o = 0)

theorem Sum.right : Right Sum.text Sum.source := fun M A o has taken => text_right M A _ _ Sum.accepted o has taken
theorem Nested.right : Right Nested.text Nested.source := fun M A o has taken => text_right M A _ _ Nested.accepted o has taken
theorem Deep.right : Right Deep.text Deep.source := fun M A o has taken => text_right M A _ _ Deep.accepted o has taken

end LoomText
