Frozen picks for actual extraction:
1. DivisionWidths.lean (exact quotient+remainder combined bit width range incl exceptional 3,2,7); selected over ordinary arithmetic identities. Retain original +3 convention as an explicitly removable offset.
2. BinaryRows.lean (packed GF(2) row selection contradiction soundness; not a solver).
3. BitClique.lean (bounded bit-intersection recursive search; complete existence/witness, not general optimal solver).
4. PackedSort.lean (all binary inputs in columns, bad-mask witnesses, zero-one transfer; known zero-one theorem alone not an export rationale).
5. PopCount.lean (width-general field doubling and periodic mask construction, not fixed BitVec32).
CslibFrontier Boolean netlist truth tables already demonstrate packed lane-evaluation theorem (do not export circuits); CLRS-Lean demonstrates ordinary feasible potentials and shortest path; Mathlib has Lucas, Pell, clique/color and polynomial structures; SAT has established LRAT. Selection is specialized usable core interfaces plus not-found exact forms, not novelty. Freeze before any compiler test. Five standalone files imported only Init, no shared unbound library. Preserve source lineage in each; use small ordinary mathematical examples with decide where computationally decidable, audit headline theorem and examples without native_decide. No general performance claim.
