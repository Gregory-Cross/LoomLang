# Review of 0367: a checker for the homology of finite 2-dimensional complexes

**Verdict: PASS WITH NITS.** No false claim was accepted, every complex with at most 5 points has an accepted certificate, and all ten prices hold on the reference evaluator, RP2 and Klein included. The one weighty nit: the author's wrong inputs are ten kinds only. They miss 70 of 88 removals that let a wrong input through.

## What can be relied on

- SOURCE and INFERENCE. If the program returns `homology.0(b0,b1,b2,t)`, the first three members are a simplicial complex with sorted, unrepeated simplices, and its integral homology is Z^b0, Z^b1 + sum of Z/t_i, Z^b2, with t_i > 1 and each t_i dividing the next. This rests on my reading of all 47 definitions and on the runs below.
- Any other ending says nothing about the shape. A wrong certificate gives `0`; a wrong kind gives `0` or none (`option.0`), so a caller must test for `homology.0`, not for "not 0".
- SOURCE. The prices of the ten shapes are exact on the reference evaluator.
- INFERENCE. The price bound of PRICE.md is right for accepted inputs. It has no practical use: about 2 * 10^188 for the empty complex, which costs 3786.

## (a) Proof against program

Each case of the list was followed through the program graph.

| Case | Where it is caught | In PROOFS.md |
|---|---|---|
| isolated points, no edge, no triangle | root row (v,0,e); 0-row and 0-column matrices have their shape checked | yes |
| triangle with an unlisted edge, or a wrong edge number | `faceok` compares both ends of all three edges | yes |
| repeated or unsorted simplices | `lex2`, `lex3`, `edgeok`, `triok` | yes |
| forest does not span, or has a cycle | `ntscan` h20 (equal labels), `parentok` h94 (depth falls) | yes |
| order of the other edges, one missing, one twice | `ntscan` h60 and copies, h245 | yes |
| sign of a face | `bscan` against `entryExpected` | yes |
| pivot -1, or a pivot that is no unit | `reduce` h83, `changed` | yes |
| torsion list with 1 or 0, wrong order or length | `diagclaim` | yes |
| no divisibility, e.g. (2,3) in place of (6) | `divisions` | yes |
| residual larger than the last matrix | `finish` h13, h27 | wrong reason, see nit 2 |
| wrong kinds, extra members, zero with a sign | none never equals 1; exact lengths; `zrow.1(a)` is -a-1, so there is no second zero | not treated, nit 3 |

No missing case makes the theorem false. The change of basis (subtree sums, signed tree edges, fundamental cycles) is a correct integral argument, not a rational one. H2 is the kernel of the reduced matrix, because the tree rows of a cycle follow from the others.

## Findings, by weight

**1. NIT, missing tests.** Each of the 295 refusing sites was replaced once by its accepting continuation (`logs/guards.log`). The same guard often counts twice, as inner comparison and outer gate.

| Result of the removal | Sites |
|---|---|
| noticed by the author's wrong inputs, and it matters | 18 |
| **not noticed, a false claim gets through** | **52** |
| **not noticed, something that is no simplicial complex gets through** | **15** |
| **not noticed, a torsion list not in normal form gets through** | **3** |
| not noticed, redundant | 86 |
| never reached by any of my inputs, dead by the argument below | 27 |
| dead: a loop counter above its limit | 94 |

The author's wrong inputs here are the 240 of PANEL.json and 2 of the reader. 120 of the 240 change the claim of one ring, the other 120 are six changes with a running number. So no test covers these, among others (`z(j,a)` stands for `zrow.j(a)`):

- One component cut in two (`ntscan` h20): `[2,[[0,1]],[],[[0,0,1],[1,0,1]],[0],[[]],[],[1,0,[[]],[[]],[[z(0,1)]],[[z(0,1)]],[],[],[[]],[]],[2,1,0,[]]]` claims two pieces and a ring for a segment.
- No root at all (`parentok` h94, depth must fall): `[2,[[0,1]],[],[[0,1,0],[0,1,0]],[],[],[],[0,0,[],[],[],[],[],[],[],[]],[0,0,0,[]]]` claims that a segment is empty.
- A root that names a parent edge (`forestscan` h47): the ring `01,02,12` with forest `[[1,1,0],[1,0,2],[1,2,1]]` and no other edge listed claims `[1,0,0,[]]`: the ring is gone.
- `B` and `D` made up (`snfcheck` s169, UA = B): the filled triangle with `D=B=[[0]]` claims `[1,1,1,[]]`.
- A 2 taken as a pivot (`reduce` h83), a torsion order other than the diagonal entry (`diagclaim` h218), a second row of a larger residual (`finish` h13), an edge or a triangle twice (`lex2`, `lex3`).

PROPOSED: `WRONG-INPUTS.json`, 33 wrong inputs, each refused by the unchanged program on the reference evaluator with my exact price, each naming the removals it notices. They cover 67 of the 70. `patches/0001-wrong-inputs.patch` adds them to the author's folder. The last three (`divisions` s4, s18, `snfcheck` s225) need torsion 2 and 3 together: RP2 beside a Z/3 disc, 19 points, 11,660,266 work, list (2,3) in place of (6). `tests.py` builds it; it is left out for its size.

**2. NIT, PROOFS.md, pivot section.** "Check residual m,n and equality to current entire A (dimensions verified by snfcheck and previous cells)". `snfcheck` never sees r and c. The two comparisons in `finish` (h13, h27) do this work, and they are needed: `equalmat` reads only r rows and c columns, so a larger residual with one more row changes the rank unseen. Smallest found: a hollow tetrahedron with a fifth point joined to two corners, last matrix `[[0]]`, residual `[[0],[1]]`.

**3. NIT, PROOFS.md.** Wrong kinds are not treated. A comparison with something that is no number gives none, a choice on none gives none, and no gate takes none for 1. One sentence would do.

**4. NIT, REPORT.md and PAGE.md, now outdated.** RP2 and Klein are given as incomplete natively because of the output cap. With a streamed reading both finish and match (below). So does the largest edgeless case, n = 7351.

**5. NIT, PRICE.md.** The bound counts (S+1)^(F+2) events for one step of a loop. On my accepted inputs, events are at most 6.3 (N+1)^3 (H+3), and work is at most 6.1 per event. PROPOSED: count the longest path through each loop body and state a bound that a user can use. The number 6.3 is measured, not proved.

## Why the 86 unnoticed removals are redundant

INFERENCE, each checked against the graph; the runs gave no counterexample.
- Checks for the kind number, in `edgeok`, `triok`, `faceok`, `frow`, `reduce`, `finish`, `main`: the value is compared again later, and none then refuses.
- Upper limits (`frow` h37, h51, h65; `edgeok` h45; `triok` h73; `faceok` h6; `parentok` h0; `reduce` h37, h51; `ntscan` h48 and copies; `diagclaim` h205): `get` outside gives none. The depth limit isn't needed for termination, as depths fall anyway.
- Lengths and matrix shapes (`matok`, `rowscan`, `vecscan`, `vecok`, `main` h0, h91, h155, `reduce` h8, h110, `snfcheck` s92 to s151): too short gives none, too long is never read. The accepted inputs were true claims with idle extra members. A bad entry in U, Ui, V or Vi can hide only behind a factor 0, and an invertible matrix has no zero row or column.
- Said twice: `triok` h49, h61 (the edges are sorted), `parentok` h78 (`ntscan` h20), `finish` h0 (`snfcheck` s0), `diagonal` s24 (`diagclaim` h10), sign of q in `divisions`.
- The 27 never reached: a comparison repeated inside its own other outcome (`lex2`, `lex3`, `diagclaim`), or a check already made by the caller (`snfcheck` s0 to s70, `diagclaim` h10).

## (d) Prices

SOURCE, `logs/prices.log`: work/construction/events, author = my evaluator = reference evaluator for all ten. RP2 279302/19241/51103 (9 s), Klein 1488307/106181/258571 (45 s), results `⟨1,0,0,⟨2⟩⟩` and `⟨1,1,0,⟨2⟩⟩`. All 250 predictions of the author agree with my evaluator.
SOURCE, `logs/family.log`, `logs/flat7351.log`: n = 7351 costs 9998762/739436/1169551, also natively (183 s); n = 7352 costs 10000222, above 10M (my evaluator). Work falls at powers of two (n = 64, 128, 256, 8192), as the author allows for; n = 8192 costs 10841621.
The bound of PRICE.md held on 6983 accepted inputs. Its proof: the loop counts, the width H and the price per event were followed and are right. PRICE.md rightly says that no bound in n, e, f alone exists.

## Coverage

My homology comes from the full boundary matrices, without a forest: own normal form, compared with ranks modulo 2, 3, 5, 7 and a 61-bit prime. Certificates come from my own builder.

| Run | Box | Accepted, all true | Refused |
|---|---|---|---|
| `complete` | all 6338 complexes on 0 to 5 named points; up to 4 points three certificates each, 5 points one each | 6590 | 0 |
| `claims` | all 126 complexes up to 4 points, b0 0..5, b1 0..4, b2 0..2, list (), (1), (2), (0) | 126 | 45,234 |
| `cheat` | the same 126, some 80 kinds of consistent cheats, places drawn where many | 728 | 58,755 |
| `cheat r` | the same with random forests | 685 | 58,809 |
| `mutate` | 9 small inputs: all 4098 single changes; every pair for the empty complex, 5000 drawn pairs for each other | 12 | 50,049 |
| `torsion` | RP2, Klein, Z/2, Z/3, Z/2+Z/2, RP2 with 3 points: certificates, claims, cheats | 31 | 1207 |
| `random` | 375 drawn complexes, 5 to 8 points, at most 12 drawn triangles, 12 cheats each, stopped after 60 s | 427 | 4448 |

The accepted cheats are harmless changes: another valid certificate, or a parent depth raised but still valid.
Planted faults: the changed programs of (c) are the plants. My 16,320 inputs notice all 18 that the author's notice and 70 more. On the reference evaluator, each of the 70 changed programs accepts a wrong input (`logs/tests.log`).
A drawn sample of 100 inputs (25 accepted, 75 refused) agreed with the reference evaluator in result, work, construction and events.
My first forest builder never left an edge at a root out of the tree, and my first cheats had no triangle repeated at a distance. Both hid needed guards (`forestscan` h47, `lex3` h48 and h70) as "redundant" until corrected.

## Not run

- NOT RUN: complexes of 6 or more points exhaustively; torsion above 4; all pairs of changes outside the empty complex.
- NOT RUN: removal of two guards at once; faults in the definitions that compute numbers (`mul`, `add`, `dot`, `changed`, `skip`, `rootcount`, `entryExpected`).
- NOT RUN: the author's scripts; n = 7352 natively.
- The pictures and the cited book pages were not checked.

## Addendum by the lead reviewer

SOURCE. On my own evaluator all ten shapes give the stated groups and prices, all 240 wrong inputs of the author are refused, and so are the 33 new ones (`lead-checks/lead67.log`). PROPOSED: `patches/0002-page-larger-shapes.patch` settles finding 4 for PAGE.md.
