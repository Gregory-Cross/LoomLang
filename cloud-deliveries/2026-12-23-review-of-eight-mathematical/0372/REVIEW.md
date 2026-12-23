# Review of 0372: who wins, with evidence

**Verdict: PASS WITH NITS.** No false claim was accepted, and no true claim lacked an accepted certificate. The price bound is proved for all accepted inputs. The full tic-tac-toe board, which the author left open, runs to the end in the reference evaluator. It gives a draw.

## What can be relied on

- SOURCE (`PROGRAM.json`, own runs) and INFERENCE (own reading of the proof): if the program returns `game.0`, `game.1` or `game.2`, the supplied graph is well formed. The value of `start` is then P1 wins, P2 wins or draw. Infinite play counts as a draw.
- INFERENCE: every well-formed finite graph has an accepted certificate for the true value. The author's argument is right.
- Not covered: that the graph is the game it is named after. The author says so in `PROOFS.md`. The newcomer page does not (finding 2).
- A refusal says nothing about the game. A true claim with an odd certificate is refused, for example draw rank 1 or a choice that is not n at an end.

## The full tic-tac-toe board (SOURCE: `ttt.log`, `close.log`)

Own generator, own minimax on boards, own value iteration on the graph, own certificates.

| Start | Positions / moves | Value | Work | Construction | Paid events | Reference evaluator |
|---|---:|---|---:|---:|---:|---|
| empty board | 5,478 / 16,167 | draw | 11,644,290 | 681,254 | 2,113,107 | same |
| empty board, late boards numbered first | same | draw | 11,562,608 | 681,254 | 2,113,107 | same |
| empty board, up to turning and mirroring | 765 / 2,096 | draw | 1,471,163 | 86,079 | 286,912 | same |
| X on an edge (largest proper start) | 1,902 / 4,966 | draw | 3,708,357 | 217,131 | 699,403 | same |
| X in a corner | 1,870 / 4,791 | draw | 3,626,940 | 212,627 | 684,953 | same |
| X in the centre | 1,837 / 4,616 | draw | 3,553,835 | 208,561 | 672,063 | same |

- All numbers the author claims are confirmed. 1,902 is the largest of all 5,477 proper starts. Four starts reach it.
- The work is 16 percent above the author's limit of 10 million. That limit was the author's own. The start also passes admission (walk 60,198 of 100,000, the author's count; the run was admitted).
- The run took 214 s with other jobs beside it and wrote 6,522,805,858 bytes of record. The output, not the calculation, stopped the author. Our evaluator needs 0.4 s.
- The five starts that the author's output limit cut off: see `close.log`. Each was given exactly the author's price as allowance and returned with exactly the author's numbers.

**Show it to a stranger? Yes, with two conditions (PROPOSED).** The claim is known to everyone and can be tried by hand. There are 255,168 ways to play, and 5,478 rows of evidence replace them. First, say that Loom checks the graph, not the rules of the board; the step from board to graph is about 20 lines outside Loom. Second, do not offer the full start as the first thing to run: it is 700 KB and writes 6.5 GB. Let them run the two-row draw (`cycle-draw`, work 2,654) and report the full board as a measured result. The 765-position version is lighter, but it adds a symmetry argument that Loom does not check.

## Findings, by weight

1. **A missing test, for a guard that soundness needs.** SOURCE (`guards-0.log`, `guards-1.log`): without the test of the label at an end (`endProof.s000`), a win of P1 passes as a win of P2. Smallest input: rows `((1,1,()),)`, certificate `((2,0,1),)`, start 0, claim 2. The changed program returns `game.1`, the real one `truth.0`; both were run in the reference evaluator. None of the author's 249 panel inputs that were run nor the 6 reader starts changes its answer. The 120 false claims all carry the honest certificate, so they only test the last comparison.
2. **The page leaves out what is not checked.** `PAGE.md` calls the tic-tac-toe result open, which it no longer is. It also does not say that the step from board to graph is unchecked. Correction: `patches/PAGE.patch`. It changes a file whose hash is in `OUTPUT_BINDINGS.json`, so that needs a new binding.
3. **Ten more guards that the author's inputs do not notice.** Three let a malformed graph through, one an input of five fields, six a true claim with irregular evidence. The list is below. One is close to a false claim: without `graphRow.s040`, an end won by P1 that also has a move to itself is accepted as a draw.
4. **A case missing in `PROOFS.md`: values of the wrong kind.** The proof speaks of numbers and tuples only. The program does refuse the rest. INFERENCE: an accepting path needs `truth.1` from `eq`, `le` or `lt` at each guard. Those give `truth.1` only if both sides are numbers; otherwise they give none, and no branch takes none. One such sentence closes the gap.
5. **Small slack in `PRICE.md`.** The path family is said to be refused at admission from n = 11,112. The real edge is 11,089: walk 100,007, refused by the reference evaluator, while 11,088 (walk 99,998) enters. The statement is true and the frontier 6,671 does not change.
6. **The bound is loose.** For the empty board it gives work 638,989,983, which is 55 times the real price. It is good as a proof, not as an allowance.

## The proof against the program (task a)

INFERENCE, each line read against the 19 definitions:

| Case | Where the program treats it | In the proof |
|---|---|---|
| dead end; end with moves | `endLabel`, `stateProof.s035`; `graphRow.s040` | yes |
| infinite play | rank must fall at every step of a win | yes |
| owner of a draw row can enter their own win | `allDraw`, over all moves | yes |
| opponent of a draw row can enter their own win | the same test, on the opponent's rows | yes |
| start out of range; certificate length; unused choice | `check.s029`, `check.s034`, `endProof.s012`, `winProof.s009` | yes |
| unreachable rows | all rows are checked; a bad one refuses a true claim | yes |
| extra fields | `check.s000`, `graphRow.s000`, `certRow.s000` | yes |
| wrong kinds | give none, which no guard accepts | **no** (finding 4) |

## Coverage

| Box (SOURCE, log) | Inputs | Accepted | Refused |
|---|---:|---:|---:|
| n = 1, wide box with wrong kinds, whole program (`small-one.log`) | 777,600 | 10, all true | 773,100 malformed, 3,000 false, 1,490 true claim with faulty evidence |
| n = 2, all 196 games, all labels 1..3, ranks 0..2, choices 0..2, starts 0..2, claims 1..3 (`small-two.log`) | 1,285,956 | 536, all true | 571,536 false, 285,232 true, 428,652 start out of range |
| n = 2, shape faults | 2,744 | 0 | 2,744 |
| n = 3, all 10,648 games with all 110,592 certificates (`small-three.log`) | 1,177,583,616 pairs, by joining | 36,494, all with the right labels | the rest |
| n = 4 to 8, random, with 1 to 3 changes (`small-rand.log`) | 150,000 | 23,989, all true | 41,280 false, 84,731 true |

- Complete: all 392 pairs (game, start) for n = 2, all 10,648 games for n = 3, and 50,000 random true certificates are accepted.
- n = 3 was joined from 456,192 runs of the program's own `stateProof`. The join is INFERENCE from the program: one row reads its own certificate row, and the labels and ranks of the others. It agreed with the whole program on 60,000 draws (10,051 accepted).
- Own solver: value iteration. It was compared with playing out all pairs of positional strategies on all games of n = 2, 2,000 games of n = 3 and those of the first 3,000 random games that have 4 or 5 positions.
- Planted faults (`small-planted.log`): `allDraw` ignored gives 12 false claims accepted for n = 2; "rank may stay equal" gives 424.
- Author's inputs: 249 of 249 verdicts, prices and event counts agree with our evaluator. The 6 reader starts agree in the reference evaluator (`close.log`).
- Price (`price.log`): block sizes recounted from the program and equal. Every price of `add`, `sub` and `compare` is under U for all widths up to 39, and at the corners up to 399. The bound held for 12,405 accepted inputs. The path costs 9,999,534 at 6,671 and 10,001,157 at 6,672.
- The reference evaluator and ours agree on 120 random starts: value, prices, events.

## Guards (task c)

93 changes on the refusing branches, one at a time. Our list has 107,635 refused inputs. Each change was also tried on the author's panel (without the full board) and reader starts.

**Not noticed by the author, and needed.** These inputs belong in the tests. Each is accepted by the changed program and refused by the real one, both in the reference evaluator.

| Guard | Rows | Certificate | start, claim |
|---|---|---|---|
| `endProof.s000` (**false claim**) | `((1,1,()),)` | `((2,0,1),)` | 0, 2 |
| `graphRow.s040` | `((1,1,(0,)),)` | `((3,0,0),)` | 0, 3 |
| `graphRow.s021` | `((0,0,()),)` | `((1,0,1),)` | 0, 1 |
| `graphRow.s000` | `((1,1,(),0),)` | `((1,0,1),)` | 0, 1 |
| `check.s000` | `((1,1,()),)` | `((1,0,1),)` | 0, 1, and a fifth field 0 |
| `check.s034` | `((1,1,()),)` | `((1,0,1),(1,0,1))` | 0, 1 |
| `certRow.s020` | `((1,1,()),(1,0,(0,)))` | `((1,0,2),(1,3,0))` | 0, 1 |
| `drawProof.s000` | `((1,0,(0,)),)` | `((3,1,0),)` | 0, 3 |
| `endProof.s007` | `((1,1,()),)` | `((1,1,1),)` | 0, 1 |
| `endProof.s012` | `((1,1,()),)` | `((1,0,0),)` | 0, 1 |
| `winProof.s009` | `((1,1,()),(2,0,(0,)))` | `((1,0,2),(1,1,0))` | 0, 1 |

**Redundant one at a time** (INFERENCE, and no input found in our list):

- The third branch of the six loops: the counter starts at 0 and rises by 1.
- `check.s025`, `check.s029`: a missing length or row gives none, which a later test refuses.
- `check.s040`, `check.s045`: the claim must equal a label that is already checked.
- `certRow.s006`, `certRow.s013`, `graphRow.s031`: ranks fall to an end, whose label is 1 to 3. Without `graphRow.s031`, `certRow.s013` still refuses.
- `certRow.s027`, `chosenWin.s000`, `drawProof.s005`, `movesValid.s004`, `graphRow.s036`: a position outside a tuple gives none.
- `winProof.s000`: no rank is below 0.

They cost little and make the program easier to read. Two of them may not be removable together. Keep them.

## NOT RUN

- The author's scripts, the archive and the binding hashes.
- The outside sources named in `PROOFS.md` and `SOURCES.md` (no network).
- Other certificates for the empty board that might fit under 10 million; only two numberings were priced.
- Removal of two guards at a time. The compiler. Anything on Windows.
- Some runs took longer than a minute (`small-two` 131 s, the guards about 18 minutes in two processes, the large boards up to 7 minutes), because other jobs shared the machine.
