import Text.Kernel
/-
A program of the shelf whose definitions hand their last calls to one another (examples/15-divisible-by-three): its text has a driver.
-/
namespace LoomText4
open LoomE4

set_option maxRecDepth 1000000

text_file Three.text "../texts/three.c.txt"

/-- Is a number, given by its binary digits, divisible by three? Three definitions, one for each remainder. -/
def Three.source : Source :=
  ⟨[], [⟨"main", ["w"], .plain (.op "go" (.call 1) ((.cons (.loc "word" 0) (.cons (.lit "start" "zero") .nil))))⟩, ⟨"rest0", ["w", "i"], .plain (.caseOf
    "look" (.op "left" (.prim .compare) ((.cons (.loc "i1" 1) (.cons (.op "size" .len ((.cons (.loc "w1" 0) .nil))) .nil)))) ⟨"order", 3⟩ (.arm
    0 (.caseOf "read" (.op "which" (.prim .compare) ((.cons (.op "digit" .get ((.cons (.loc "w2" 1) (.cons (.loc "i2" 2) .nil)))) (.cons (.lit
    "unit" "one") .nil)))) ⟨"order", 3⟩ (.arm 0 (.op "zero" (.call 1) ((.cons (.loc "zero_word" 2) (.cons (.op "zero_next" (.prim .add) ((.cons
    (.loc "zero_i" 3) (.cons (.lit "zero_1" "one") .nil)))) .nil)))) (.arm 1 (.op "one" (.call 2) ((.cons (.loc "one_word" 2) (.cons (.op
    "one_next" (.prim .add) ((.cons (.loc "one_i" 3) (.cons (.lit "one_1" "one") .nil)))) .nil)))) (.els (.lit "other" "no"))))) (.els (.lit
    "end" "yes"))))⟩, ⟨"rest1", ["w", "i"], .plain (.caseOf "look" (.op "left" (.prim .compare) ((.cons (.loc "i1" 1) (.cons (.op "size" .len ((.cons
    (.loc "w1" 0) .nil))) .nil)))) ⟨"order", 3⟩ (.arm 0 (.caseOf "read" (.op "which" (.prim .compare) ((.cons (.op "digit" .get ((.cons (.loc
    "w2" 1) (.cons (.loc "i2" 2) .nil)))) (.cons (.lit "unit" "one") .nil)))) ⟨"order", 3⟩ (.arm 0 (.op "zero" (.call 3) ((.cons (.loc
    "zero_word" 2) (.cons (.op "zero_next" (.prim .add) ((.cons (.loc "zero_i" 3) (.cons (.lit "zero_1" "one") .nil)))) .nil)))) (.arm 1 (.op
    "one" (.call 1) ((.cons (.loc "one_word" 2) (.cons (.op "one_next" (.prim .add) ((.cons (.loc "one_i" 3) (.cons (.lit "one_1" "one")
    .nil)))) .nil)))) (.els (.lit "other" "no"))))) (.els (.lit "end" "no"))))⟩, ⟨"rest2", ["w", "i"], .plain (.caseOf "look" (.op "left" (.prim
    .compare) ((.cons (.loc "i1" 1) (.cons (.op "size" .len ((.cons (.loc "w1" 0) .nil))) .nil)))) ⟨"order", 3⟩ (.arm 0 (.caseOf "read" (.op
    "which" (.prim .compare) ((.cons (.op "digit" .get ((.cons (.loc "w2" 1) (.cons (.loc "i2" 2) .nil)))) (.cons (.lit "unit" "one") .nil))))
    ⟨"order", 3⟩ (.arm 0 (.op "zero" (.call 2) ((.cons (.loc "zero_word" 2) (.cons (.op "zero_next" (.prim .add) ((.cons (.loc "zero_i" 3)
    (.cons (.lit "zero_1" "one") .nil)))) .nil)))) (.arm 1 (.op "one" (.call 3) ((.cons (.loc "one_word" 2) (.cons (.op "one_next" (.prim .add)
    ((.cons (.loc "one_i" 3) (.cons (.lit "one_1" "one") .nil)))) .nil)))) (.els (.lit "other" "no"))))) (.els (.lit "end" "no"))))⟩]⟩

theorem Three.accepted : accepts Three.text Three.source = true := by
  rw [accepts_chars Three.text.toList_eq]; decide +kernel

theorem Three.right : Right Three.text Three.source := text_right _ _ Three.accepted

end LoomText4
