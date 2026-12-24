# Can a statement be emptied unseen?

Words. A *planted change* alters a definition or a statement and mends the proofs so that the folder still builds; it is *noticed* if a check fails. *As delivered*: the build plus the authors' own statement check (A: `checks/ProthStatements.lean` of 0595; B has none besides its examples, which are part of the build). *Now*: `checks/check.py --faults` of [proofs/03-audit.patch](proofs/03-audit.patch), whose audit writes every statement out with the words under it unfolded.

SOURCE: [results/plant.txt](results/plant.txt) (as delivered, `tools/plant.py`) and [results/check-faults.txt](results/check-faults.txt) (now, 27 faults: the 15 of the base, 2 file swaps, these 10).

| Planted change, each builds | As delivered | Now |
|---|---|---|
| A: a yes no longer says prime | noticed | noticed |
| A: the theorems speak of a program with one definition more than the file | **not** | noticed |
| A: a right certificate needn't get its yes (↔ becomes →) | noticed | noticed |
| A: the allowance is no longer a formula (∃ p instead of `allowance x`) | noticed | noticed |
| A: a proof file makes Lean skip the examples | **not** | noticed |
| B: "no solution" means anything (`Inconsistent := True`) | **not** | noticed |
| B: a row may be wider than the system (`Valid` weakened) | **not** | noticed |
| B: the two kinds of yes are run together (solvable ∨ unsolvable) | **not** | noticed |
| B: the theorems speak of a program with one definition more | **not** | noticed |
| B: the theorem holds only without a schedule | **not** | noticed |

As delivered 3 of 10, now 10 of 10. The two file swaps (an operand of `lt` exchanged in each JSON file) are noticed now; as delivered nothing compared B's Lean program with its file in a check (its `GraphDump596` did once, by hand), and A's comparison lived in a checker extension for the older folder 0585.

**What can't be emptied without breaking a proof** (SOURCE, tried while choosing the ten): A's `Good` and `input` are pinned by `yes_iff_good` to what the program does, and `allowance` by `allowance_unique`. B's `Solves` and `dot` are pinned from both sides: weaker breaks `contradiction_sound`, stronger breaks `sat_sound`. B's `Inconsistent` and `Valid` are pinned by nothing but the audit.

**True of nothing?** A: `Good 17 1 4 3` holds and `Good 17 1 4 2` doesn't, both in the audit; with `yes_iff_good` the program says 1 to the first. B: one input of each kind gets its yes (`exampleSat`, `exampleUnsat`). B has no converse theorem, so "every right w gets its yes" rests on the 300 random runs of [results/false-claims.txt](results/false-claims.txt), not on a proof.

**The kernel's word** (SOURCE, [results/check.txt](results/check.txt), [results/fresh.txt](results/fresh.txt)): the build has no warning, no theorem of the folder or of those under it rests on more than `propext`, `Classical.choice`, `Quot.sound`, and `leanchecker` reads all 40 modules again.
