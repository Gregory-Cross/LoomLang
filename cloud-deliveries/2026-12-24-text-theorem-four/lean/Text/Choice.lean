import Text.Real
/-
Five texts with choices, as the emitter wrote them (texts/*.c.txt), and what the theorem says of each. `accepts` is computed by the kernel.
-/
namespace LoomText
open LoomE3

text_file Larger.text "../texts/larger.c.txt"
text_file Double.text "../texts/double.c.txt"
text_file Pair.text "../texts/pair.c.txt"
text_file Branch.text "../texts/branch.c.txt"
text_file Ways.text "../texts/ways.c.txt"

/-- The second program of the shelf (examples/02-larger-number): the larger of x and 6, `case_of` with one arm and an else. -/
def Larger.source : Source :=
  ⟨[], [⟨"main", ["x"], (.caseOf "look" (.op "test" (.prim .compare) ((.cons (.loc "a" 0) (.cons (.lit "b" "six") .nil)))) ⟨"order", 3⟩
    (.arm 0 (.lit "low" "six") (.els (.loc "rest" 0))))⟩]⟩

/-- The sixth program of the shelf (examples/06-check-a-double): two lets, and a `case_of` in the body. -/
def Double.source : Source :=
  ⟨[], [⟨"main", ["p"], (.letIn "n" (.op "readN" .get ((.cons (.loc "p0" 0) (.cons (.lit "idx0" "zero") .nil)))) (.letIn "q" (.op "readQ"
    .get ((.cons (.loc "p1" 1) (.cons (.lit "idx1" "one") .nil)))) (.caseOf "look" (.op "test" (.prim .compare) ((.cons (.op "calc"
    (.prim .add) ((.cons (.loc "q1" 0) (.cons (.loc "q2" 0) .nil)))) (.cons (.loc "n1" 1) .nil)))) ⟨"order", 3⟩ (.arm 1 (.lit "yes"
    "true") (.els (.lit "no" "false"))))))⟩]⟩

/-- A frozen test of edition 3 with a `case_of` in one site at both places of a `prim`.
compiler/m2/editions/E3/tests/documents/an-analysis-in-one-site-at-both-places-of-a-prim.json -/
def Pair.source : Source :=
  ⟨[], [⟨"d", ["p"], (.op "x" (.prim .add) ((.cons (.letIn "y" (.caseOf "u" (.loc "v" 0) ⟨"option", 2⟩ (.els (.lit "z" "n"))) (.lit "w"
    "n")) (.cons (.letIn "y" (.caseOf "u" (.loc "v" 0) ⟨"option", 2⟩ (.els (.lit "z" "n"))) (.lit "w" "n")) .nil))))⟩]⟩

/-- A frozen document with three `case_of`.
compiler/m2/editions/E3/tests/documents/branch-variables-outlive-their-subjects.json -/
def Branch.source : Source :=
  ⟨[("a", 1)], [⟨"d", ["p"], (.op "r" .tup ((.cons (.caseOf "x" (.op "xs" (.cas ⟨"a", 1⟩ 0) ((.cons (.op "xv" (.prim .add) ((.cons (.loc
    "x1" 0) (.cons (.loc "x2" 0) .nil)))) .nil))) ⟨"a", 1⟩ (.arm 0 (.loc "xb" 0) .nil)) (.cons (.caseOf "y" (.op "ys" (.cas ⟨"a", 1⟩ 0)
    ((.cons (.op "yv" (.cas ⟨"a", 1⟩ 0) ((.cons (.loc "y1" 0) .nil))) .nil))) ⟨"a", 1⟩ (.arm 0 (.loc "yb" 0) .nil)) (.cons (.caseOf "z"
    (.op "zs" (.cas ⟨"a", 1⟩ 0) ((.cons (.op "zv" .tup ((.cons (.loc "z1" 0) .nil))) .nil))) ⟨"a", 1⟩ (.arm 0 (.loc "zb" 0) .nil))
    .nil)))))⟩]⟩

/-- This one is made for the test: a choice as the value of a `let`, one behind another's else, arms that share a cell, paths with temporaries
and a variable of their own. -/
def Ways.source : Source :=
  ⟨[("mark", 5)], [⟨"main", ["x"], (.letIn "r" (.caseOf "a" (.op "s" .get ((.cons (.loc "u" 0) (.cons (.lit "i" "one") .nil)))) ⟨"option",
    2⟩ (.arm 1 (.letIn "p" (.loc "y" 0) (.op "z" (.prim .add) ((.cons (.loc "z1" 0) (.cons (.loc "z2" 1) .nil))))) (.arm 0 (.op "q" .tup
    ((.cons (.loc "q1" 0) .nil))) .nil))) (.caseOf "t" (.loc "t1" 0) ⟨"mark", 5⟩ (.arm 2 (.loc "t2" 0) (.els (.caseOf "t3" (.loc "v" 0)
    ⟨"order", 3⟩ (.els (.op "v2" .tup ((.cons (.lit "v3" "one") (.cons (.loc "v4" 0) (.cons (.loc "v5" 1) .nil)))))))))))⟩]⟩

set_option maxRecDepth 100000

theorem Larger.accepted : accepts 64 Larger.text Larger.source = true := by
  rw [accepts_chars Larger.text.toList_eq]; decide +kernel
theorem Double.accepted : accepts 64 Double.text Double.source = true := by
  rw [accepts_chars Double.text.toList_eq]; decide +kernel
theorem Pair.accepted : accepts 64 Pair.text Pair.source = true := by
  rw [accepts_chars Pair.text.toList_eq]; decide +kernel
theorem Branch.accepted : accepts 64 Branch.text Branch.source = true := by
  rw [accepts_chars Branch.text.toList_eq]; decide +kernel
theorem Ways.accepted : accepts 64 Ways.text Ways.source = true := by
  rw [accepts_chars Ways.text.toList_eq]; decide +kernel

theorem Larger.right : Right 64 Larger.text Larger.source := text_right _ _ _ Larger.accepted
theorem Double.right : Right 64 Double.text Double.source := text_right _ _ _ Double.accepted
theorem Pair.right : Right 64 Pair.text Pair.source := text_right _ _ _ Pair.accepted
theorem Branch.right : Right 64 Branch.text Branch.source := text_right _ _ _ Branch.accepted
theorem Ways.right : Right 64 Ways.text Ways.source := text_right _ _ _ Ways.accepted

end LoomText
