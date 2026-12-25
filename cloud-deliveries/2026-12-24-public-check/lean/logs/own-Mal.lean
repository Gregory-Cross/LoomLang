import LoomE4
open LoomE4
-- a program whose entry reads a variable that has no value
def bad : Program := ⟨[], [⟨"f", 1, .plain (.loc ⟨"f", "a"⟩ 7)⟩], 0⟩
example : Runs bad none (.nat 0) ⟨5, 5⟩ (outcome bad none (.nat 0) ⟨5, 5⟩) := runs_iff.2 rfl
#eval (repr (outcome bad none (.nat 0) ⟨5, 5⟩).result).pretty
#eval bad.admitted
