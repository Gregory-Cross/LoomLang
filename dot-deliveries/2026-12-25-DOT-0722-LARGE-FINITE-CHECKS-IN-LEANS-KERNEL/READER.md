# Independent recipe reader: triangle

**Execution: NOT RUN.** This is a hand application of RECIPE.md only. Lean was not invoked; neither installed version, command success, elaboration, kernel checking, nor printed axiom output was independently established. The recipe targets Lean 4.34 core.

## Hand calculation

Take the triangle on vertices 0, 1, 2, with undirected edges 01, 02, 12. Its row masks (bit j indicates an edge to j) are:

| Vertex | Neighbours | Mask |
|---|---|---:|
| 0 | 1, 2 | 6 |
| 1 | 0, 2 | 5 |
| 2 | 0, 1 | 3 |

For colours [0,1,2], row count and colour-list length are both three. The masks are symmetric, contain no diagonal bits, and contain no bits outside the three-vertex domain. Each encoded edge has different endpoint colours and all colours belong to the intended range 0–2. The three row predicates are therefore [true,true,true]; I predict good = true.

For colours [0,1,0], the row count is still correct, but edges 0→2 and 2→0 have equal colours. The row predicates are [false,true,false]; I predict good = false. This refutes that particular proposed colouring, not the existence of any proper two-colouring (although this graph separately admits no such colouring).

## Proposed Lean check

Use the same import and definitions from the recipe verbatim in Tiny.lean, replacing path4 and its audit with:

```lean
theorem triangleOK : good [6,5,3] [0,1,2] = true := by decide
theorem triangleBad : good [6,5,3] [0,1,0] = false := by decide
#print axioms triangleOK
#print axioms triangleBad
```

The prescribed commands would be `lean --version` and then `lean -j1 Tiny.lean`. **Both NOT RUN.** Actual installed version and all outputs unknown. The prediction is that these closed Boolean equality statements admit ordinary `by decide` proofs and that the printed audits contain neither a native-computation axiom nor sorryAx. This is not an observed Lean result.

## Reader assessment

- Clear: how to encode a fresh non-path graph, how to translate the hand calculation to closed propositions, how to include a negative control, and how to attempt the ordinary decide proof and axiom audits. No interpreter result or native-evaluated proof is substituted. The definitions check adjacency inequalities but do not independently establish all graph-domain or colour-range conditions; those were established by hand above.
- Unverified: the specific Lean 4.34 support and elaboration of the code, and the shape of its actual axiom listing. The optional `by decide +kernel` route explicitly needs version-specific confirmation and was not attempted.
- Missing for a reader extending the recipe: a concrete Lean example of splitting a whole proof into independently proved row statements and subsequently combining them. The present unsplit tiny example does not need this. Likewise, the recommendation about getD is guidance rather than a worked replacement. Neither omission prevents the hand application.
- Standing: hand-check PASS for the two concrete predictions; Lean execution NOT RUN. No claim that the recipe establishes graph-colourability in general, any cost advantage, or an independent kernel audit.
