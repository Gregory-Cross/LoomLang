import Text.Kernel
/-
Three texts with calls, as the emitter wrote them (texts/*.c.txt), and what the theorem says of each. `accepts` is computed by the kernel.
-/
namespace LoomText4
open LoomE4

set_option maxRecDepth 1000000

text_file Sum.text "../texts/sum.c.txt"
text_file Walk.text "../texts/walk.c.txt"
text_file Loop.text "../texts/loop.c.txt"

/-- The third program of the shelf (examples/03-recursive-sum): `sum` calls itself, and adds behind the call. -/
def Sum.source : Source :=
  ⟨[], [⟨"main", ["x"], .plain (.op "startSum" (.call 1) ((.cons (.loc "n" 0) .nil)))⟩, ⟨"sum", ["n"], .plain (.caseOf "look" (.op "test" (.prim .compare)
    ((.cons (.loc "a" 0) (.cons (.lit "b" "zero") .nil)))) ⟨"order", 3⟩ (.arm 1 (.lit "done" "zero") (.els (.op "step" (.prim .add) ((.cons
    (.loc "head" 0) (.cons (.op "tail" (.call 1) ((.cons (.op "dec" (.prim .sub) ((.cons (.loc "n2" 0) (.cons (.lit "one" "one") .nil))))
    .nil))) .nil)))))))⟩]⟩

/-- The fourth (examples/04-tuple-sum): a recursion over the places of a tuple, with two parameters. -/
def Walk.source : Source :=
  ⟨[], [⟨"main", ["p"], .plain (.op "go" (.call 1) ((.cons (.loc "tuple" 0) (.cons (.lit "idx" "zero") .nil))))⟩, ⟨"walk", ["t", "i"], .plain (.caseOf
    "look" (.op "test" (.prim .compare) ((.cons (.loc "idx" 1) (.cons (.op "size" .len ((.cons (.loc "t1" 0) .nil))) .nil)))) ⟨"order", 3⟩ (.arm
    1 (.lit "done" "zero") (.els (.op "step" (.prim .add) ((.cons (.op "field" .get ((.cons (.loc "t2" 0) (.cons (.loc "i2" 1) .nil)))) (.cons
    (.op "tail" (.call 1) ((.cons (.loc "t3" 0) (.cons (.op "inc" (.prim .add) ((.cons (.loc "i3" 1) (.cons (.lit "one" "one") .nil)))) .nil))))
    .nil)))))))⟩]⟩

/-- A frozen test of edition 3 with a call of its own definition in last place, inside a `let` and a path: a jump.
compiler/m2/editions/E3/tests/documents/a-loop-that-ends.json -/
def Loop.source : Source :=
  ⟨[("a", 2)], [⟨"d", ["p"], .plain (.op "x" .tup ((.cons (.op "y" (.call 1) ((.cons (.loc "z" 0) .nil))) .nil)))⟩, ⟨"f", ["q"], .plain (.letIn "x" (.loc
    "y" 0) (.caseOf "z" (.loc "w" 0) ⟨"a", 2⟩ (.arm 0 (.loc "u" 0) (.arm 1 (.op "v" (.call 1) ((.cons (.loc "k" 0) .nil))) .nil))))⟩]⟩

theorem Sum.accepted : accepts Sum.text Sum.source = true := by
  rw [accepts_chars Sum.text.toList_eq]; decide +kernel
theorem Walk.accepted : accepts Walk.text Walk.source = true := by
  rw [accepts_chars Walk.text.toList_eq]; decide +kernel
theorem Loop.accepted : accepts Loop.text Loop.source = true := by
  rw [accepts_chars Loop.text.toList_eq]; decide +kernel

theorem Sum.right : Right Sum.text Sum.source := text_right _ _ Sum.accepted
theorem Walk.right : Right Walk.text Walk.source := text_right _ _ Walk.accepted
theorem Loop.right : Right Loop.text Loop.source := text_right _ _ Loop.accepted

end LoomText4
