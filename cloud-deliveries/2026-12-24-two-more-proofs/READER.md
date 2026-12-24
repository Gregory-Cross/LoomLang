# The reader of the package

A subagent with its own context read the first form of the package, which I had written. It changed nothing. Verdicts: theorem 13 PASS, theorem 11 PASS, package PASS WITH NITS.

SOURCE (its report): it followed the definitions down and compared them with a model of its own in Python. For 11 about 96,000 pairs of graph and rotation, with loops, repeated edges, single points, several parts, no points: `points`, `edges`, `faces` always agreed with an independent count, so `faces` is the number of orbits; points − edges + faces was always even and at most 2; K5 and K3,3 have no rotation with 2 in all, and each has one after an edge is removed. For 13 it took 1,200 random codes, with no rows, equal rows, words of no place. Its scripts aren't in this folder.

| Finding | Done |
|---|---|
| 1. The new planted faults all stop at the build; the pins in `Audit.lean` for 11 and 13 had never been seen to fail | four faults added: two weakened theorems with all proofs mended, two definitions written otherwise. Each now fails at the audit |
| 2. The pin of `Chain` allowed a wider relation; `least_pos`, `one_step`, `enters_…` were pinned by name only; "so that none can be weakened unseen" was too much | leastness, and the four statements, pinned; sentence changed: `Runs` is left to the checks of `../E3` |
| 3. The README's reading list left out seven short definitions | added |
| 4. "Can be drawn" without "without crossings", three times | mended |
| 5. "Six proved programs", and a vague sentence for the front page | mended |
| 6. "Each definition once true, once false" wasn't so | "main definitions", and two examples added |
| 7. A comment gave a lemma for more than it says | mended |
| 8. "Every code has a certificate" is false for the code with one word | mended |
| 9. Three general lemmas stood in special files; a few short macros and lemmas are doubled for 11 and 13 | lemmas moved; the doubled ones stay: they name each program's own numbers for `eq`, `le`, `lt` |

The mended text passed the checks and was not read a second time.
