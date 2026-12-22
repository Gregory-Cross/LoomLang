# Rank-body alternatives

**INFERENCE.** The clock pairing generator and matrix are held fixed. All prices include the executed paper rank phase only. A stop is a paid prefix, not a rank answer or a completed comparative price. Full completed whole-run costs are in RANK-ALTERNATIVES.json.

| t | XOR-row implementation | Outcome | Rank | Rank paid | Rank W / C | Whole-run max frames | Scope |
|---|---|---|---|---|---|---|---|
| 4 | fold + restore | returned | 2 | 294 | 510 / 87 | 5 | complete |
| 4 | direct-cons | returned | 2 | 250 | 436 / 72 | 5 | complete |
| 4 | two-at-a-time | returned | 2 | 238 | 422 / 72 | 5 | complete |
| 6 | fold + restore | returned | 4 | 15,259 | 26,059 / 4,499 | 5 | complete |
| 6 | direct-cons | returned | 4 | 11,115 | 18,555 / 2,819 | 17 | complete |
| 6 | two-at-a-time | returned | 4 | 10,212 | 17,624 / 2,819 | 10 | complete |
| 8 | fold + restore | returned | 8 | 1,423,193 | 2,455,317 / 423,564 | 5 | complete |
| 8 | direct-cons | CAPPED | — | 1,579 | 2,382 / 101 | 64 | 64 open-frame ceiling |
| 8 | two-at-a-time | returned | 8 | 885,309 | 1,547,785 / 238,944 | 55 | complete |

**INFERENCE · Depth shapes.** One-cell direct construction waits for its recursive tail before formation. On the first nontrivial XOR of the 105-column H8 matrix the unsafeguarded stack would need 3+104=107 frames. Two-cell direct construction makes two cons cells per activation; with at most 104 cells it needs at most 3+ceil(104/2)=55 frames. It does not provide any width-independent frame guarantee. The selected reversible-accumulator loop needs only one extra restore helper regardless of row length. The base rank body holds at most four function frames within rank; five remains the whole-program bound.

**INFERENCE · Decision.** Two-at-a-time changes rank work by -907,532 at t=8 relative to fold + restore. It is a measured width-8 option, not the selected width-growing program. Retain fold + restore for its fixed frame bound and the fully cross-checked single document body; revisit a bounded per-width policy only if an owner wants that tradeoff.

