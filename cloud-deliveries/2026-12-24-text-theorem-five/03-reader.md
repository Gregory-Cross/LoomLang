# The reader of texts: ten texts by another hand

Written 2026-12-24T22:01:09Z. SOURCE, run here. The ten were made by a subagent that didn't open a Lean file; each compiles, and each was run beside the unchanged text ([reader/RESULT.md](reader/RESULT.md), [reader/run.log](reader/run.log)).

| Wrong text | What | Seen in a run | `textcheck` |
|---|---|---|---|
| 1 `sum` | the digest of the same program with another value for the literal `one` | every start of the program is refused, exit 2 | **accepted** |
| 2 `sum` | a ticket table for 15 frames | input 62: exit 2, smaller ones the same | refused |
| 3 `turns` | one local in an inner second branch reads the other parameter | (33,9) becomes (17,9), exit 0 | refused |
| 4 `shared` | the second copy of a site counts its own visits | visit 1 for 2, all else the same, exit 0 | refused |
| 5 `walk` | `014` for `14`: C reads octal | exit 2 | refused |

**Number 1 is the known hole, and it is the only one that was found:** of 55,092 changes in one place in five texts 10 were accepted, all in the digest. It is no contradiction to the theorem, which speaks of runs that begin. But it is the reason why "the text of *this* program" isn't quite what is checked. PROPOSED: `textcheck` compares the digest with the document's (compiled Lean or the script around it), step (d) of the old road.

| Right text | What | `textcheck` | Need it be refused? |
|---|---|---|---|
| 1 `turns` | functions and literals in another order, larger tables | **accepted** | |
| 2 `sum` | blanks, a comment, arrays with other names | refused | No, but a reader that allows it must understand C's blanks and comments. The price is a proof about a lexer |
| 3 `walk` | another loop for the sweep, `(cell){0}` for the spare cell | refused | No. The second is one more form of `Stmt.print` |
| 4 `branch` | two cells emptied in the other order | refused | No: `releases_beside` holds for any order without repetition |
| 5 `loop` | `while` for `goto` | refused | No, but it is another program of C |

INFERENCE: refusing them costs nothing today. The reader has one text for one program on purpose: `read_exact` says that a text is read only if printing gives it back, and this is why nothing can hide in it. Should the emitter ever change one of these places, `Stmt.print` changes with it.

**By the way:** a table size had no upper bound (mended in both patches here).

NOT RUN: clang for these ten, Windows.
