# Review of 0371, a gallery of checkers
Time: 2026-12-23T13:13:05Z

## Verdict: PASS WITH NITS
No false claim was shown by the pinned programs through gallery.py, in 668,814 cases with a false claim in stated boxes and 14,400 more with changed evidence.
One way to a wrong SHOWN exists (finding 1): the evaluator is exchanged between the hash check and the run. It needs somebody or something that writes the evaluator file, so I count it as a fault of the tool's guard, not as a false statement of the gallery. A patch closes it.

## What can be relied on, and for what
- SOURCE. SHOWN from gallery.py with the checked evaluator means: the pinned program, on exactly the question in the file, returned the positive value for that kind of claim, with a record that adds up. In my boxes the claim was then always true.
- SOURCE. My evaluator is another build (another hash). All 53 rows of the author's PANEL-RUN.log and SUPPLEMENT.log came out equal, record hashes included; the byte totals 232,017,766 and 99,839,620 also. All 45 rows of CONTROLS.log are equal.
- SOURCE. All prices I looked up in REPORT.md are right: 189/15, 796/62, 3678/222, 5445/433, 6834/495, 11210/694, 2897/234, 8155/468, 13406/835, 8626/630, 53749/4635, 6387/521, 18668/1005, 3389/262.
- START-HERE.md and GALLERY.md quote no prices. Their numbers are the three caps (64 MiB, 1 GiB, 5 s: as in the code), the hash and the small examples, which are right.
- NOT_SHOWN and UNKNOWN say nothing about the claim. The pages say so clearly.
- It is not shown that the programs are right for all sizes. Boxes are boxes.

## Findings, by weight
1. **The evaluator is hashed before the wait for the lock, and run after it** (SOURCE). gallery.py hashes the file, then waits for the lock, then starts whatever lies at that path. The page asks for the shared *build* lock: the wait is just the time in which a build may replace the evaluator. Smallest example, in scripts/attacks.py: hold the lock; start the tool on examples/01-prime-false.json (4 is prime); replace the evaluator by a forger that puts 2 in the place of 4 and calls the real one; release. Answer: `SHOWN: the specified claim is shown (work 189, construction 15)`, exit 0. The record check can't notice it: the program's input stands in the record only as a label (`input_14`). patches/gallery.patch hashes again under the lock; the attack then gives UNKNOWN.
2. **With any other build, no visitor gets anything but UNKNOWN** (SOURCE). An evaluator built from the repository's sources had hash 0324e185..., not c2712bb7.... Then every claim ends with `UNKNOWN ... wrong evaluator binary`, the first example too. START-HERE.md says "rebind and revalidate" and gives no way. I changed the constant EV_SHA in a scratch copy. patches/pages.patch gives a way: accept the new build only if all 53 rows with record hashes come out equal.
3. **Most genuine stops are called malformed** (SOURCE). Example 01-prime needs 189 work and 15 construction. Of the 204 smaller allowances (work 0..188, construction 0..14), 192 end with `ValueError: structure after stop` and no price; only 12 say "run stopped or failed". Smallest: `--construction 14`. The reason: after a stop inside the subject of a case_of the evaluator writes one `analysis-subject-cut` line for each open subject, and the tool forbids lines after a stop. The status stays UNKNOWN, so nobody is misled about the claim. The author's cut controls use work 0 only. The patch repairs it: 204 of 204.
4. **The author's tests notice 7 of 66 removed guards** (SOURCE, logs/guards.log). Among those not noticed: the hash of the evaluator, of the catalogue and of the template; every check of a question's domain; numbers as whole numbers (2.0 as a prime is then SHOWN); `leaf` 1 for true. Their only questions outside a domain are `question: 5`. My own_tests.py notices 46; 19 are noticed by neither.
   The 19 fall in three groups (INFERENCE): a later check catches the same case (Pell d<2, unknown planarity claim, only one record line, stop, exit code of the evaluator, missing evidence); the lines guard shapes that a real evaluator doesn't write; and caps, time limit, lock, exit code of the tool, start size, which I didn't test there. The exit code is tested in attacks.py.
5. **The author's tests never fail by exit code** (SOURCE). test_gallery.py, controls.py and test_supplement.py print `"match": false` and end with 0. On a busy machine (three processes on four cores) the five-second limit made test_supplement.py report false matches; alone it passes.
6. **Conditions that the page leaves out** (SOURCE, logs/extra.log). The `mod` method takes only the primes 2, 3, 5, 7: x^2+1 modulo 11 with a correct row is NOT_SHOWN. Labels in `generators` must be different: C3 with [1,1] is NOT_SHOWN. Degree 6 is stated as allowed, but x^6+x+1 modulo 2 meets the record cap (113,818 work); degree 5 fits.
7. **Reader B's question fits after all** (SOURCE). C6 against S3 is SHOWN with the method `generators` (53568/2891). With `full` it exceeds the cap. The page should say so; it is in the patch.
8. **Files are overwritten without a word** (SOURCE). `--record` on the claim file replaces the claim; `--start` on the evaluator destroys the evaluator, after its hash was accepted. The run then is UNKNOWN.
9. **The answer does not repeat the claim** (SOURCE). "the specified claim is shown" is true but must be read beside the file. PROPOSED: print the question in the line.
10. Smaller: a missing argument ends with exit 2, not 1 as the page says. A file that doesn't exist is "NOT_A_QUESTION". START-HERE.md never names GALLERY.md. A true shortest-path certificate with another asserted distance is UNKNOWN, while all other failed claims are NOT_SHOWN; the page says so. The word SHOWN is part of NOT_SHOWN: look at the exit code or at `status`, not with a text search.

## Attacks on the tool that failed
SOURCE, logs/attacks.log, 73 calls of the command line: 72 as they should be, 1 wrong (finding 1).
Extra members (program, template, pool, grant, start) at three places; members twice; true, 2.0, 1e400, NaN, negative, text and Arabic digits for a number; 5000 digits; 100,000 nested brackets; text after the object; a claim text that contains the positive line; questions with no vertices, no rows, no generators, one element; loops as K5; g = 0; negative Smith diagonal; the zero word as a shorter word; a template or catalogue with one blank more; an evaluator of another hash; an environment variable that makes the evaluator write to the error stream.

## Coverage
| Checker | Box (exact text in logs/boxes.log) | false claims | shown | true claims shown |
|---|---|---|---|---|
| prime | n 2..60; leaf, all g with true, composite, missing, doubled, changed rows | 24105 | 0 | 191 |
| composite | n 2..30, all factor lists up to length 2 | 4362 | 0 | 52 |
| Pell | d 2..7: all periods of 1 row, 2 rows; d 2..200: true period and changes | 86111 | 0 | 318 |
| Smith | 1 by 1 all; 5000 random up to 3 by 3 | 26616 | 0 | 3758 |
| no integer solution | 1 by 1 all; 12,000 random up to 2 by 2 | 70277 | 0 | 3486 |
| shortest walk | all graphs n 1..2 with up to 2 edges; 6000 random n 1..5 | 138729 | 0 | 25988 |
| no path, unbounded | the same small graphs, every set, every closed walk up to 2 | 87874 | 0 | 563 |
| planar | all multigraphs n up to 3 with up to 3 edges; K33, K5: every rotation | 11248 | 0 | 1054 |
| K5, K33 | subdivisions; one path missing and replaced | 2877 | 0 | 6 |
| polynomial | degree 1..6 | 32285 | 0 | 1064 |
| code | all codes n up to 3, part of n = 4 | 157673 | 0 | 3993 |
| groups | all tables of order 1..2, order 3 with identity, Latin squares of order 4, 5 | 26657 | 0 | 328 |
| all | | 668814 | 0 | 40801 |

- Truth was computed another way each time: trial division, tables of walks, search for the least pair, gcds of minors, Euler's count and the known K5 and K33, search for factors, all words, all triples. 19,084 of the false code claims (d = 0) were refused by the adapter, all others by the programs.
- Every piece of evidence that I built as correct was accepted, but for 34 group cases with a repeated generator (finding 6).
- 36 false questions with 400 changed evidences each: 0 shown (logs/fuzz.log).
- Boxes ran on e3. On the real evaluator: 225 runs drawn from the examples and changed evidence, status, price and number of steps equal in all; 51 single questions (sizes and conditions).
- Planted faults (logs/plant2.log): one branch of one case_of in a checker's program sent to another body. The boxes then show a false claim for 1 of 150 (Pell), 2 of 78 (Smith), 14 of 150 (integer obstruction), 5 of 48 (groups), 11 of 150 (code), 11 of 150 (extension), 1 of 90 (prime), 2 of 60 (planar), 3 of 150 (polynomial), 21 of 150 (shortest). Most such changes make a program refuse more, so a low count is expected; for prime and Pell the evidence that the box is sharp stays thin. With `--plant` (truth turned round) the boxes fail.

## The walk
WALK.md: 15 own claims, 8 true and 7 false, three attempts; at the end 8 SHOWN and 7 NOT_SHOWN. One attempt was lost to the hash, one to my own mistake in a Pell period, which the tool refused without saying where.

## What belongs into the tests
scripts/own_tests.py as it stands: 140 checks, about 4 seconds. First of all: the three hashes, one question outside the domain for each condition, `leaf` 1, 2.0, a cut at each allowance below the price, the exchange under the lock. And an exit code of 1 when a row does not match.

## NOT RUN
- The evaluator with the pinned hash. The author's proofs of the programs were not read; the programs were tested, not proved.
- Exchange of a file in the short time between the second hash and the start. The patch leaves it open; whoever holds the lock closes it for builds.
- Memory cap and lock with two tools at once. Other systems than Linux (the tool imports fcntl and resource, so it can't start on Windows; INFERENCE).
- The strong and extension claims beyond n = 4, but for three questions with n 4 to 6; planar claims for graphs with more than 3 vertices, except K5, K33 and K33 with one more edge.

## How to repeat
Copy the gallery, set EV_SHA to the hash of your evaluator, then `python3 -B scripts/X.py COPY` with LOOM_EVAL set; boxes, fuzz, plant2, sizes and extra also take the folder of e3.py, guards a scratch folder. Longest box 52 s with two processes; plant2 up to 7 minutes and all of guards about 40, in parts by its FROM and TO.
Patches: patches/gallery.patch, patches/pages.patch, both checked with `git apply --check`. With them all 98 rows of the author's tests and all of own_tests.py pass.
