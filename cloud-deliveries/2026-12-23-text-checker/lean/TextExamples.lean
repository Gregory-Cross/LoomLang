import LoomE3.TextProof
/-
The conditions are met by a real program, and planted faults break them. The cells are those of the emitter's text.
d(p) = f(p, 0)        f(n, s) = case compare(n, 0) of order 2 -> f(n - 1, s + n) else s
-/
namespace LoomE3.Text

private def s (o : String) : Site := ⟨"f", o⟩

/-- The body of f. The numbers: the variable of the branch, the two operands of the sum, and where the new n goes. -/
def bodyF (x n1 n2 n' : Nat) : A :=
  .caseOf (s "an") (.node (s "c") (.prim .compare) .value (.cons (.loc (s "n1") 0 3) (.cons (.lit (s "z") (.nat 0) 4) .nil)) 5) order
    (.cons 2 x (.node (s "again") (.call 1) .jump
      (.cons (.node (s "less") (.prim .sub) .value (.cons (.loc (s "n2") 1 3) (.cons (.lit (s "o") (.nat 1) 4) .nil)) n')
      (.cons (.node (s "more") (.prim .add) .value (.cons (.loc (s "s2") 2 n1) (.cons (.loc (s "n3") 1 n2) .nil)) 8) .nil)) 9) .nil)
    (.some (.loc (s "s1") 1 9)) 9

def ap (b : A) : AP :=
  [(1, .node ⟨"d", "cf"⟩ (.call 1) .call (.cons (.loc ⟨"d", "p"⟩ 0 1) (.cons (.lit ⟨"d", "z"⟩ (.nat 0) 2) .nil)) 3), (2, b)]

def program (b : A) : Program := ⟨[], (ap b).zipWith (fun a n => ⟨n, a.1, .plain a.2.erase⟩) ["d", "f"], 0⟩

/-- The emitter's cells: 2 for the variable, 6 and 7 for the operands of the sum, 5 for the new n. -/
theorem good : Checked (ap (bodyF 2 6 7 5)) (program (bodyF 2 6 7 5)) where
  size := rfl
  body := by
    intro g d b h h'
    match g with
    | 0 => cases h; cases h'; rfl
    | 1 => cases h; cases h'; rfl
    | n + 2 => simp [ap] at h'
  ok := by
    intro g b h
    match g with
    | 0 => cases h; decide
    | 1 => cases h; decide
    | n + 2 => simp [ap] at h
  entry := ⟨_, rfl⟩

/-- So its text is right for every input, every allowance and every stop, with 64 frames. -/
theorem good_runs (σ : Schedule) (x : Value) (k : Pair) : ∃ o, Runs (program (bodyF 2 6 7 5)) σ x k o ∧
    (TEnds (ap (bodyF 2 6 7 5)) 64 σ (tstart (ap (bodyF 2 6 7 5)) (program (bodyF 2 6 7 5)) x k) (.stop o) ∨
     TEnds (ap (bodyF 2 6 7 5)) 64 σ (tstart (ap (bodyF 2 6 7 5)) (program (bodyF 2 6 7 5)) x k) .guard) := text_runs good σ x k

/-! Planted faults: the conditions fail. -/
example : okBody (ap (bodyF 1 6 7 5)) 1 (2, bodyF 1 6 7 5) = false := by decide   -- the variable in the cell of a parameter
example : okBody (ap (bodyF 5 6 7 5)) 1 (2, bodyF 5 6 7 5) = false := by decide   -- the variable in the cell of the subject
example : okBody (ap (bodyF 2 6 6 5)) 1 (2, bodyF 2 6 6 5) = false := by decide   -- two operands in one cell
example : okBody (ap (bodyF 2 5 7 5)) 1 (2, bodyF 2 5 7 5) = false := by decide   -- an operand over the argument that waits
example : okBody (ap (bodyF 2 6 7 0)) 1 (2, bodyF 2 6 7 0) = false := by decide   -- the new n into the cell of the old one
/-- a call of itself that isn't in last place may not jump -/
example : okBody [(1, .node (s "t") .tup .value (.cons (.node (s "c") (.call 0) .jump (.cons (.loc (s "l") 0 1) .nil) 2) .nil) 3)] 0
    (1, .node (s "t") .tup .value (.cons (.node (s "c") (.call 0) .jump (.cons (.loc (s "l") 0 1) .nil) 2) .nil) 3) = false := by decide

#print axioms text_runs
#print axioms text_no_fault
#print axioms good_runs
end LoomE3.Text
