import Text.Right
/-
How the kernel computes `accepts` for a text that `text_file` has read.
-/
namespace LoomText4

/-- `accepts` on a list of characters. -/
def acceptsChars (l : Chars) (p : Source) : Bool :=
  match (guess l).filter fun t => t.plain && t.print = l with
  | some t => p.laid t
  | none => false

theorem accepts_chars {text : String} {l : Chars} (h : text.toList = l) (p : Source) : accepts text p = acceptsChars l p := by
  unfold accepts acceptsChars read; rw [h]; rfl

end LoomText4
