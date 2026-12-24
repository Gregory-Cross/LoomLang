import Text.Called
/-
Two more texts with calls, as the emitter wrote them (texts/*.c.txt), and what the theorem says of each. `accepts` is computed by the kernel.
-/
namespace LoomText4
open LoomE4

set_option maxRecDepth 1000000

text_file Entry.text "../texts/entry.c.txt"
text_file Turns.text "../texts/turns.c.txt"

/-- A frozen document whose entry calls itself, not in last place: the text has the entry twice.
compiler/m2/editions/E3/derived/DC-ordinary.json -/
def Entry.source : Source :=
  ⟨[], [⟨"d", ["p"], .plain (.caseOf "test" (.op "cmp" (.prim .compare) ((.cons (.loc "n" 0) (.cons (.lit "z" "v0") .nil)))) ⟨"order", 3⟩ (.arm 1
    (.lit "done" "v0") (.els (.letIn "next" (.op "again" (.call 0) ((.cons (.op "dec" (.prim .sub) ((.cons (.loc "m" 0) (.cons (.lit "one" "v1")
    .nil)))) .nil))) (.loc "back" 0)))))⟩]⟩

/-- This one is made for the test: `even` and `odd` call each other, and `odd` also itself in last place, behind two choices and a `let`; so one of its
paths jumps and the other two give a value. -/
def Turns.source : Source :=
  ⟨[], [⟨"main", ["x"], .plain (.letIn "r" (.op "a" (.call 1) ((.cons (.loc "b" 0) (.cons (.lit "z" "zero") .nil)))) (.op "t" .tup ((.cons (.loc "t1"
    0) (.cons (.loc "t2" 1) .nil)))))⟩, ⟨"even", ["n", "acc"], .plain (.caseOf "k" (.op "c" (.prim .compare) ((.cons (.loc "c1" 0) (.cons (.lit "c2"
    "one") .nil)))) ⟨"order", 3⟩ (.arm 0 (.loc "d" 2) (.els (.op "e" (.call 2) ((.cons (.op "m" (.prim .sub) ((.cons (.loc "m1" 0) (.cons (.lit
    "m2" "one") .nil)))) (.cons (.op "w" (.prim .add) ((.cons (.loc "w1" 1) (.cons (.loc "w2" 0) .nil)))) .nil)))))))⟩, ⟨"odd", ["n", "acc"],
    .plain (.caseOf "k" (.op "c" (.prim .compare) ((.cons (.loc "c1" 0) (.cons (.lit "c2" "one") .nil)))) ⟨"order", 3⟩ (.arm 0 (.loc "d" 2) (.els
    (.letIn "e" (.op "m" (.prim .sub) ((.cons (.loc "m1" 0) (.cons (.lit "m2" "one") .nil)))) (.caseOf "f" (.op "g" (.prim .compare) ((.cons
    (.loc "g1" 0) (.cons (.lit "g2" "five") .nil)))) ⟨"order", 3⟩ (.arm 0 (.op "h" (.call 1) ((.cons (.loc "h1" 1) (.cons (.loc "h2" 3) .nil))))
    (.els (.op "j" (.call 2) ((.cons (.loc "j1" 0) (.cons (.op "j2" (.prim .add) ((.cons (.loc "j3" 2) (.cons (.loc "j4" 0) .nil))))
    .nil)))))))))))⟩]⟩

theorem Entry.accepted : accepts Entry.text Entry.source = true := by
  rw [accepts_chars Entry.text.toList_eq]; decide +kernel
theorem Turns.accepted : accepts Turns.text Turns.source = true := by
  rw [accepts_chars Turns.text.toList_eq]; decide +kernel

theorem Entry.right : Right Entry.text Entry.source := text_right _ _ Entry.accepted
theorem Turns.right : Right Turns.text Turns.source := text_right _ _ Turns.accepted

end LoomText4
