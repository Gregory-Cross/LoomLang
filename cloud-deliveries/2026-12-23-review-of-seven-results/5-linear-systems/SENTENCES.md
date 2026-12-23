# Every sentence of FIRST-EXAMPLE.md

L = line. Evidence "run" = I ran it (DIARY.md, logs here); "hand" = I computed it; "proof" = follows from PROOF.md, whose program is the one proved and tested in the earlier review (same SHA-256, see REVIEW.md). Questions and commands to the reader are judged by whether they can be answered or followed.

| # | L | Sentence (shortened) | Verdict | Evidence |
|---|---|---|---|---|
| 1 | 1 | Believing "no solution" without redoing the search | TRUE | hand |
| 2 | 3 | Do these equations have a rational solution? | TRUE (question) | no |
| 3 | 9 | Somebody says no; three numbers (1,-2,1) | TRUE | hand |
| 4 | 10-11 | Multiply, add: left (0,0,0), right 1 | TRUE | hand |
| 5 | 11 | No solution can satisfy 0=1 | TRUE | |
| 6 | 12 | Certificate: evidence you can check without the search | TRUE | definition |
| 7 | 13 | Finding may be expensive or by a program you don't trust | TRUE | |
| 8 | 13 | Checking this one needs a few exact products and sums | TRUE | 9+3 products |
| 9 | 14 | (1,-2,2) gives (7,8,9) | TRUE | hand |
| 10 | 14 | That is not a certificate | TRUE | |
| 11 | 15 | The system still has no solution | TRUE | #4 |
| 12 | 15 | The refusal concerns the evidence, not the opposite claim | TRUE | |
| 13 | 19 | A = matrix, b = vector | TRUE | definition |
| 14 | 20 | At least one certificate, of exactly one kind | TRUE | proof; also m=0 and n=0 |
| 15 | 21 | Solution: Az=db, d>0, x=z/d | TRUE | |
| 16 | 22 | Contradiction: uA=0, ub≠0 | TRUE | |
| 17 | 23 | 0=(uA)x=u(Ax)=ub≠0 | TRUE | |
| 18 | 24 | Row reduction gives one or the other | TRUE | my solve5.py does it, 700 systems |
| 19 | 25 | Clear denominators in either case | TRUE | |
| 20 | 25 | Rational, not integer solvability | TRUE | |
| 21 | 27 | The program receives system and candidate | TRUE | PROGRAM-FULL.json, `check` |
| 22 | 27 | Checks lengths, shapes, all coefficients, conditions before accepting | TRUE | proof; search5.log |
| 23 | 28 | It never searches | TRUE | the graph has no search |
| 24 | 28 | The proof explains why the two conclusions imply the equations | TRUE | PROOF.md:11-16 |
| 25 | 29 | Not machine-checked; you rely on evaluator and on your input | TRUE | |
| 26 | 30 | Need not rely on the finder | TRUE | |
| 27 | 30 | PROGRAM.md explains the checker | TRUE, but | PROGRAM.md:2 and :31 name PROGRAM-SCALAR.json, checker.py and starts/, none of which is in the folder |
| 28 | 32 | Choices are written name.number(payload) | TRUE | |
| 29 | 32 | ⟨⟩ is the empty tuple | TRUE | |
| 30 | 33 | These are actual results | TRUE | all three run again |
| 31 | 36 | contradiction.0: accepted, no rational solution | TRUE | run |
| 32 | 37 | truth.0: wrong certificate or malformed input | TRUE | run |
| 33 | 38 | solution.0: x=2/3, y=1/3 | TRUE | run: 3256, 222, 731 events; hand |
| 34 | 40 | option.0 also means not accepted | TRUE | earlier review; a start of make-start.py never produced it here |
| 35 | 40 | A stop means no conclusion yet | TRUE | run with W=5 |
| 36 | 41 | Neither proves the opposite claim | TRUE | |
| 37 | 45 | On Linux with Python 3, Bash and flock, use the evaluator from the tutorial | UNCLEAR | the tutorial also wants Git, GCC, curl, make, tar, Python 3.12 |
| 38 | 47 | The evaluator must already exist | TRUE | and nothing here says how long making it takes |
| 39 | 47 | Shortest tested route here; a playground may be shorter but wasn't tested | TRUE when written | the playground IS shorter and gives the same answers and prices (run) |
| 40 | 48 | Download this tutorial folder from its branch | UNCLEAR | GitHub gives the ZIP of the branch, not of a folder |
| 41 | 49 | Copy the files into an empty folder | **FALSE as instruction** | then L62 and L80 fail: the folder holds example.start.json and wrong.start.json |
| 42 | 49 | Keep the three files together | UNCLEAR | needed, but not enough: example.json, wrong.json and two scalar starts are used too |
| 43 | 50-54 | Set the two variables | TRUE | run |
| 44 | 56 | Ordinary file paths; the lock is a shared file, not a Loom value | TRUE | |
| 45 | 57 | Only one run uses the "build slot" at a time | TRUE | of no use to a visitor alone; "build slot" is an inside word |
| 46 | 58 | The commands were run from a new folder after copying "the packaged inputs and tools" | TRUE, misleading | REPORT.md:26 says no prior generated starts were copied; the page tells the visitor to copy the files, which include them |
| 47 | 59 | No new machine or toolchain was tested | TRUE | |
| 48 | 62 | first command | **FALSE** as printed after L49 | exit 2, File exists |
| 49 | 63 | second command | TRUE | run; on the shipped start |
| 50 | 66-68 | example.json is ... | TRUE | same value as the shipped file |
| 51 | 70 | Write your own JSON with these shapes | TRUE | tool5.log; the key n for a system without equations is not mentioned |
| 52 | 71 | For a solution use ... | TRUE | run |
| 53 | 72 | 72 lines, only the standard library, unchanged checker data | TRUE | counted; SHA-256 |
| 54 | 73 | Writes a new start: program and input with allowances | TRUE | 300 of 300 random starts hold the input |
| 55 | 73 | Rejects malformed shapes with words, not a traceback | TRUE for shapes | one traceback: 200,000 nested brackets |
| 56 | 74 | Prints a preview, not the Loom result | TRUE | |
| 57 | 74 | A wrong certificate still gets a start | TRUE | run |
| 58 | 75 | W,C optional, default ten million | TRUE | make-start.py:32 |
| 59 | 75 | Effort and cells, not seconds or RAM | TRUE | |
| 60 | 76 | Slow for large numbers; repeated addition by the smaller factor | TRUE | `mul`, `mulLoop`; size5.log |
| 61 | 77 | Caps 1GiB, 8MB per stream, 8 s; a cap is not acceptance | TRUE, but | hides that every 5x5 system tried reaches the 8 MB |
| 62 | 78-82 | Try the wrong evidence | **FALSE** as printed after L49 | L80 exits 2; L81 works on the shipped start |
| 63 | 86 | contradiction, [6682,455], 1366 events | TRUE | run, record byte-identical |
| 64 | 87 | truth.0, [3406,227], 726 events | TRUE | same |
| 65 | 87 | This does not prove the system solvable | TRUE | clearer: it is the same unsolvable system |
| 66 | 88 | Record gives events and answer; linked-exact adds debit and balance | TRUE | "observer", "debit" not explained |
| 67 | 89 | The balance shown is after entry | TRUE | [9999999,10000000] |
| 68 | 90 | The record names the input by a label, need not hold its contents | TRUE | `"admitted_input":"v0037"` 2,225 times in my record |
| 69 | 91 | A "separate proof" of that limitation | UNCLEAR | it is a demonstration by example; elsewhere on the page "proof" is mathematical |
| 70 | 92 | Same multiplier, labels, checker | TRUE | the two starts differ only in pool.rhs, 6 and 7 |
| 71 | 92 | Both validly prove no solution | TRUE | hand |
| 72 | 94-96 | three commands | TRUE | run, cmp exit 0 |
| 73 | 98 | Byte-identical, 161565 bytes; starts differ | TRUE | run |
| 74 | 99 | The full checker showed different private digits, same answer and prices | TRUE | run: differ at line 433; 1478, 98, 364 both |
| 75 | 100 | The label is no binding to the intended system | TRUE | #73 |
| 76 | 100 | Keep the start, check A,b separately | TRUE | but the page does not say how; in the start A and b are spread over labelled entries |
| 77 | 101 | The receipt holds SHA-256 of input and record | TRUE | recomputed for the seven shipped records |
| 78 | 101 | They identify bytes, not mathematical equality | TRUE | |
| 79 | 102 | What the proof establishes; a record does not prove the machine sound | TRUE | |
| 80 | 103 | No compiler or outside-machine claim | TRUE | |

Counts: 80 entries. 73 TRUE (five of them, 27, 39, 46, 55 and 61, with the reservation written there), 3 FALSE (41, 48, 62: one fault, the shipped starts), 4 UNCLEAR (37, 40, 42, 69).
The false sentence of 0317, "the full record includes the actual input binding", is gone.
