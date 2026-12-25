import Text.Kernel
/-
Two texts with definitions by rules, as the emitter wrote them, and what the theorem says of each. Both programs are made for the test.
-/
namespace LoomText4
open LoomE4

set_option maxRecDepth 1000000

text_file Two.text "../texts/two.c.txt"
text_file Count.text "../texts/count.c.txt"

/-- Two rules: some(some p), q gives p + q; anything else gives its second part. -/
def Two.source : Source :=
  ⟨[], [⟨"main", ["x"], .plain (.op "c" (.call 1) (.cons (.loc "x1" 0) (.cons (.lit "n" "one") .nil)))⟩,
    ⟨"f", ["a", "b"], .ruled [⟨[.con1 ⟨"option", 2⟩ 1 (.con1 ⟨"option", 2⟩ 1 (.var "p")), .var "q"], .op "s" (.prim .add) (.cons (.loc "p1" 0) (.cons (.loc "q1" 1) .nil))⟩,
      ⟨[.var "u", .var "w"], .loc "w1" 1⟩]⟩]⟩

/-- Three rules: a constructor without a payload, a body that jumps, and one that hands its call over to another definition by rules. -/
def Count.source : Source :=
  ⟨[("peano", 2)], [⟨"main", ["x"], .plain (.op "c" (.call 1) (.cons (.loc "x1" 0) (.cons (.lit "n" "zero") .nil)))⟩,
    ⟨"f", ["a", "b"], .ruled [⟨[.con0 ⟨"peano", 2⟩ 0, .var "q"], .loc "q1" 0⟩,
      ⟨[.con1 ⟨"peano", 2⟩ 1 (.var "p"), .var "w"], .op "again" (.call 1) (.cons (.loc "p1" 0) (.cons (.op "s" (.prim .add) (.cons (.loc "w1" 1) (.cons (.lit "o" "one") .nil))) .nil))⟩,
      ⟨[.var "u", .var "y"], .op "g" (.call 2) (.cons (.loc "u1" 0) .nil)⟩]⟩,
    ⟨"g", ["z"], .ruled [⟨[.var "t"], .loc "t1" 0⟩]⟩]⟩

theorem Two.accepted : accepts Two.text Two.source = true := by rw [accepts_chars Two.text.toList_eq]; decide +kernel
theorem Count.accepted : accepts Count.text Count.source = true := by rw [accepts_chars Count.text.toList_eq]; decide +kernel

theorem Two.right : Right Two.text Two.source := text_right _ _ Two.accepted
theorem Count.right : Right Count.text Count.source := text_right _ _ Count.accepted

end LoomText4
