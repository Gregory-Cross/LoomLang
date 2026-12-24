# The proofs of A and B

**Built once from nothing** (SOURCE, `results/lean-build.txt`): Lean 4.34.0, one thread, 43 modules, 80 seconds. The tree: base, the patches of `three-proofs-read` that A and B name, `7-lean`, the folder of 0585, A's patches 2 to 7, B's files and `CodeGeneral` of 0588. Axioms: only `propext`, `Classical.choice`, `Quot.sound`. The whole folder check of 0585 with A in it: NOT RUN here; A reports that it fails in an older file.

**The proved programs are the delivered ones.** Printed from Lean and read from the JSON, compared byte for byte: A 9,978 bytes, B 6,678, C 23,029 (with the theorem `primeRun` of 0572, built here too).

## What the statements say

- **A, `ordinaryYes`**: a run that returns 1, with any input, allowance or interruption, had an input of the right shape, and its matching is as large as any matching of that graph. `value_yes` says that 1 comes for exactly the right certificates, `ordinaryNo` and `value_total` the rest, `exactGoodPrice` the price. Strong, and complete in both directions.
- **B, `packed_run_sound`**: a run that returns one of the two yes answers had a question of the right shape, and w solves it, or no x does. **One direction only**: nothing says that a right certificate gets its yes. A program that always says no would satisfy it. Two examples show that a yes occurs.
- `Solves` and `Inconsistent` in B hold each other: `Solves` stands plain in one yes and denied in the other, so it can be made neither empty nor always true without breaking a proof. In A the same holds for `Matching`, `Cover` and the ranges, through `value_yes`. **`Maximum` has no such hold.**
- `Valid` in B is the row length. That n fits the system that the visitor had in mind no theorem can say.

## Four changes each, with proofs that still build

`proof-checks/plant.py`; result in `results/planted.md`. "Own check" is, for A, its part of `checks/Statements.lean`; for B, `PackedExamples`, since B has no list of statements. A's digests in `pins.json` would see any changed byte until somebody renews them; I don't count that.

| Change | Own check | My pins |
|---|---|---|
| A1 `Maximum` compares the matching with itself | silent | noticed |
| A2 `Maximum` is always true | silent | noticed |
| A3 `Maximum` only against parts of the matching | silent | noticed |
| A4 `CertGood` is "the program says yes" | silent | noticed |
| B1 `Valid` is always true | silent | noticed |
| B2 `Inconsistent` is always true | silent | noticed |
| B3 the theorem speaks only of runs with allowance 0, so of none | silent | noticed |
| B4 the no-solution answer promises nothing | silent | noticed |

**The proofs as delivered are sound; 0 of 8 changes would be seen.** Statements that name a definition don't guard it. `proof-checks/MatchingPins.lean` and `RowsPins.lean` write every definition out once more (`Iff.rfl`), and show for each word one case where it is false. PROPOSED for whoever joins the proofs.
