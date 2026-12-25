import Text.Kernel
/-
What edition 4 adds: a program with its seven operations, as the emitter wrote its text (texts/seven.c.txt).
-/
namespace LoomText4
open LoomE4

set_option maxRecDepth 1000000

text_file Seven.text "../texts/seven.c.txt"

/-- Made for the test: the seven operations on the input and `three`, in one tuple. -/
def Seven.source : Source :=
  ⟨[], [⟨"main", ["x"], .plain (.op "t" .tup ((.cons (.op "o0" (.prim .mul) ((.cons (.loc "a0" 0) (.cons (.lit "b0" "three") .nil)))) (.cons (.op
    "o1" (.prim .divmod) ((.cons (.loc "a1" 0) (.cons (.lit "b1" "three") .nil)))) (.cons (.op "o2" (.prim .shl) ((.cons (.loc "a2" 0) (.cons
    (.lit "b2" "three") .nil)))) (.cons (.op "o3" (.prim .shr) ((.cons (.loc "a3" 0) (.cons (.lit "b3" "three") .nil)))) (.cons (.op "o4" (.prim
    .band) ((.cons (.loc "a4" 0) (.cons (.lit "b4" "three") .nil)))) (.cons (.op "o5" (.prim .bor) ((.cons (.loc "a5" 0) (.cons (.lit "b5"
    "three") .nil)))) (.cons (.op "o6" (.prim .bxor) ((.cons (.loc "a6" 0) (.cons (.lit "b6" "three") .nil)))) .nil)))))))))⟩]⟩

theorem Seven.accepted : accepts Seven.text Seven.source = true := by
  rw [accepts_chars Seven.text.toList_eq]; decide +kernel

theorem Seven.right : Right Seven.text Seven.source := text_right _ _ Seven.accepted

end LoomText4
