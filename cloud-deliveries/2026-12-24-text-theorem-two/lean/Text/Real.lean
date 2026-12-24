import Text.Model
/-
Four texts, as the emitter wrote them (texts/*.c.txt), and what the theorem says of each. `accepts` is computed by the kernel.
-/
namespace LoomText
open LoomE3

text_file Shelf.text "../texts/shelf.c.txt"
text_file Zero.text "../texts/zero.c.txt"
text_file Shared.text "../texts/shared.c.txt"
text_file Whole.text "../texts/whole.c.txt"

/-- The first program of the shelf (examples/01-add-and-budget): x + 2. -/
def Shelf.source : Source :=
  ⟨[], "main", "x", (.op "sum" (.prim .add) ((.cons (.loc "left" 0) (.cons (.lit "right" "two") .nil))))⟩

/-- A frozen program of edition 3 (editions/E3/mixed/ZeroSeed.json): let n = 1 - 1 in (compare(n, 1 - 1), 1 + 1). -/
def Zero.source : Source :=
  ⟨[("a", 2)], "d", "p", (.letIn "n0" (.op "n1" (.prim .sub) ((.cons (.lit "n2" "v1") (.cons (.lit "n3" "v1") .nil)))) (.op "n4" .tup
    ((.cons (.op "n5" (.prim .compare) ((.cons (.loc "n6" 0) (.cons (.op "n7" (.prim .sub) ((.cons (.lit "n8" "v1") (.cons (.lit "n9"
    "v1") .nil)))) .nil)))) (.cons (.op "n10" (.prim .add) ((.cons (.lit "n11" "v1") (.cons (.lit "n12" "v1") .nil)))) .nil)))))⟩

/-- A frozen test of edition 3 (editions/E3/tests): y + y, where y is one site, and stands for: let y = p in c + c, c one site again. -/
def Shared.source : Source :=
  ⟨[], "d", "p", (.op "x" (.prim .add) ((.cons (.letIn "y" (.loc "a" 0) (.op "b" (.prim .add) ((.cons (.loc "c" 0) (.cons (.loc "c" 0)
    .nil))))) (.cons (.letIn "y" (.loc "a" 0) (.op "b" (.prim .add) ((.cons (.loc "c" 0) (.cons (.loc "c" 0) .nil))))) .nil))))⟩

/-- All forms of this kind at once: let r = x + x in ((r, 1)[1], length(), mark.2(r)); its literal and choice are its own. -/
def Whole.source : Source :=
  ⟨[("mark", 5)], "main", "x", (.letIn "r" (.op "m" (.prim .add) ((.cons (.loc "a" 0) (.cons (.loc "a" 0) .nil)))) (.op "w" .tup ((.cons
    (.op "g" .get ((.cons (.op "t" .tup ((.cons (.loc "u" 0) (.cons (.lit "v" "one") .nil)))) (.cons (.lit "i" "one") .nil)))) (.cons
    (.op "n" .len ((.cons (.op "e" .tup .nil) .nil))) (.cons (.op "c" (.cas ⟨"mark", 5⟩ 2) ((.cons (.loc "z" 0) .nil))) .nil))))))⟩

/-- `accepts` on a list of characters. -/
def acceptsChars (l : Chars) (p : Source) : Bool :=
  match (guess l).filter fun t => t.plain && t.print = l with
  | some t => p.laid t
  | none => false

theorem accepts_chars {text : String} {l : Chars} (h : text.toList = l) (p : Source) : accepts text p = acceptsChars l p := by
  unfold accepts acceptsChars read; rw [h]; rfl

set_option maxRecDepth 100000

theorem Shelf.accepted : accepts Shelf.text Shelf.source = true := by
  rw [accepts_chars Shelf.text.toList_eq]; decide +kernel
theorem Zero.accepted : accepts Zero.text Zero.source = true := by
  rw [accepts_chars Zero.text.toList_eq]; decide +kernel
theorem Shared.accepted : accepts Shared.text Shared.source = true := by
  rw [accepts_chars Shared.text.toList_eq]; decide +kernel
theorem Whole.accepted : accepts Whole.text Whole.source = true := by
  rw [accepts_chars Whole.text.toList_eq]; decide +kernel

theorem Shelf.right : Right Shelf.text Shelf.source := text_right _ _ Shelf.accepted
theorem Zero.right : Right Zero.text Zero.source := text_right _ _ Zero.accepted
theorem Shared.right : Right Shared.text Shared.source := text_right _ _ Shared.accepted
theorem Whole.right : Right Whole.text Whole.source := text_right _ _ Whole.accepted

end LoomText
