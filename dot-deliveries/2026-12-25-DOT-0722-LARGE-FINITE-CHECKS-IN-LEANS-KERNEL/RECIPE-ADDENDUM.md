# After independent reader: concrete split pattern (NOT RUN)
The blind reader hand-checked triangle rows and requested a worked split. Keep original RECIPE.md exactly as supplied. Append this to its Tiny.lean after replacing/retaining path4; it illustrates a split conjunction of fixed row claims. Syntax/elaboration NOT RUN, as exact Lean process failed.

    theorem row0 : rowOK 2 [0,1,0,1] 0 = true := by decide
    theorem row1 : rowOK 5 [0,1,0,1] 1 = true := by decide
    theorem row2 : rowOK 10 [0,1,0,1] 2 = true := by decide
    theorem row3 : rowOK 4 [0,1,0,1] 3 = true := by decide
    theorem rowsPath4 :
        rowOK 2 [0,1,0,1] 0 = true ∧
        rowOK 5 [0,1,0,1] 1 = true ∧
        rowOK 10 [0,1,0,1] 2 = true ∧
        rowOK 4 [0,1,0,1] 3 = true :=
      ⟨row0, row1, row2, row3⟩

The aggregate of these four independent row statements is an exact mathematical condition on the path. The row count check is 4=4 by hand; use a separate lemma to identify the range/all Boolean check with the conjunction, as proposed in generated lean/graph-4-bits-split.lean (allOK_iff, chunks, confirmed). Do not re-evaluate the entire graph just to join the four facts if measuring proof sharing. The paper method is clear; no actual successful Lean compilation is claimed. A reader can also avoid indexed default semantics by explicitly proving index range for the input, which is known for these concrete examples.
