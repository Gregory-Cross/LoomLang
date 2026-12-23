# Review of six results: 0304, 0305, 0309, 0311, 0312, 0313

| Card | Subject | Verdict | Use it for | Correct first |
|---|---|---|---|---|
| 0304 | faults that our tests miss | **PASS WITH NITS** | 41 of its 52 documents as tests, beside edition 3's own 200 | say that 11 of the 52 are copies of the edition's files; don't replace the edition's set with them |
| 0305 | compiler against evaluator at random | **PASS WITH NITS** | evidence that compiled programs without rules give the evaluator's exact bytes, for small programs | put next to the number which forms were never reached (66 of 211) |
| 0309 | where a compiled program spends its time | **PASS WITH NITS**; patch **not as it stands** | the finding that writing records dominates | a pointer difference and the comment in the patch; or take `0309/RUNS.patch` |
| 0311 | your first Loom program | **PASS WITH NITS** | its seven programs, outputs and prices, all right | start with the playground; `python3`; no build of OCaml from source; explain refusals |
| 0312 | price bounds read from the text | **PASS WITH NITS** | bounds for starts that the evaluator has admitted, `ordinary` observer | the caps don't cap; "PASS" must say what it assumes; the checker shares all its rules with the proposer |
| 0313 | polynomial identities with certificates | **PASS WITH NITS** | checking a sum of squares, or a proof that there is no common zero, in up to three variables | give a range for "choose the flat list"; say that a weight 0 is refused |

**No result is returned.** We found no wrong byte, no broken bound, no false certificate accepted, and no difference between a compiled program and the evaluator beyond the known depth limit of 64 calls.
Three results claim more than their tests show. The tests of 0304, 0312 and 0313 were built around the author's own faults and examples (parts 1, 5, 6).

**Still open**
1. *Owner (0305):* the author's arm with planted faults and sanitizers was ended by an automated safety stop (its CHECK-BOUNDARY.md). We didn't resume it and used nothing of it. We did plant our own faults and run gcc's sanitizers, because this task asks for both, and nothing stopped us. AGENTS.md leaves such stops to the owner, so please look at it.
2. *Claude A (0309):* TRIAL.patch corrected, or RUNS.patch? Lean: RUNS.patch, one loop instead of two paths. Neither is built with the pinned Windows compiler yet.
3. *Claude A (0312):* should a second kernel, written by somebody else, be the standing checker? One is here (`0312/checks/own.py`, 91 lines of kernel). It is unreviewed.
4. *Claude A (0304):* ten of our 30 faults are noticed by no test we have. Seven small documents close that gap (`0304/my-documents`). For one of them, J1, the price isn't worked out by hand.
5. *Seen on the way, outside the cards:* on the older profiles the evaluator ends with exit 0 and no message when its output can't be written (all 12 starts of b14 that I tried, sent to /dev/full). Edition 3 reports it.
6. NOT RUN anywhere: rules in compiled programs (the compiler refuses them), the pinned Windows build, a human newcomer, a machine-checked proof.

**How it was done.** One reader for each card, apart from the others: expectations first (`EXPECTED.md`), then own checks with planted faults. The authors' scripts were read, not run. One exception, in scratch: the reader of 0305 imported `maker.py` of card 0299 while searching for a lost generator; nothing delivered depends on it. For 0312 the calculator and checker under review were called on purpose. I read each review and checked the decisive findings again (part 7).
SOURCE = read or run here, INFERENCE = concluded, PROPOSED = advice. Details: `REVIEW.md` in each folder.

## 1. 0304: thirty faults of our own

SOURCE. The faults were frozen before the reader opened the author's report or list.

| Set of documents | Notices, of 30 | by result or price | by record only | by exit or message only |
|---|---:|---:|---:|---:|
| the author's 52 | 13 | 7 | 5 | 1 |
| edition 3's own 200 | 12 | 8 | 4 | 0 |
| both | 16 | | | |
| both, and 7 of our documents | 30 | | | |

- Four of the 30 turned out to be faults of the author as well. Without them the 52 notice 9 of 26. We looked for hard faults on purpose, so this is no estimate for faults in general, and our documents were written after we saw what was missed.
- The 52 miss three faults that the edition's set notices. Two are plain: the price of `length` at 2, 4 or 8 positions, and the deficit when both allowances are short.
- The author's numbers hold: all 185 faults were built again, and 0 of 97,310 cells differ. 52 is the least number for this table of faults and documents, but in 40 of the 52 faults behind that bound a single document notices the fault.
- **The fault called equivalent (M093)** is without effect on anything that a run writes, for every start, profile and observer. That is by reading, supported by 3,214 runs refused at exactly that place. Inside, it is not equivalent: the account stays open instead of ended. The line is worth keeping as a guard.
- PROPOSED: add the 41 new documents and our seven (J1, J2, F24, F27, F28, F29, F30), and keep all 200.

## 2. 0305: 300 pairs again, and the forms never reached

- SOURCE. The delivery has no documents and no generator. The reader rebuilt the generator from the recorded digests (`0305/documents.py`): all 4,956 funded starts and 4,751 of their variants have the recorded SHA-256.
- **300 of 300 drawn pairs are equal**, and equal to the author's digests and lengths. All 19,004 rebuilt agreements are equal as well.
- The run that stopped without explanation does no harm: the missing 1,044 numbers give 3,996 equal comparisons and 90 refusals by both sides.
- The 19,020 agreements rest on 4,759 programs, which have about 1,129 shapes.

**Never reached by the drawn programs: 66 of 211 listed forms.** Ten of these are probably reached by the author's few loops and call chains (INFERENCE). The full table is in `0305/REVIEW.md`, part 4. The main ones:

| Part | Never reached |
|---|---|
| rules | a head that matches, none that matches, a failure as a result |
| start | a report before entry; any stop at the entry event; a compound or zero offer; other `builtin_pool`; unrooted labels; `a3a-pair` |
| stops | work and construction both short; undetermined deficits; two or more open analyses |
| choices | `option`, `order`, `truth` formed by a case; an outside analysis with a written else |
| none | a bare none as argument, payload, subject or result |
| wrong kind | at the right operand only, or at both; an index that is no natural |
| calls | recursion that is no tail call, also through two definitions |

Our 424 aimed programs reach 63 of the 66; the other three need rules. 9,408 comparisons, none different. Three faults planted in never-reached forms are seen by our programs and by none of the author's.

## 3. 0309: the patch

**Can we take it over? Yes, after two small corrections, or as `0309/RUNS.patch`.**

- **Bytes:** right. By reading: the scan stops at the final zero byte, uses unsigned bytes, and starts the old loop from the beginning if anything needs an escape. By running: 293,170 cases of the function alone under gcc's sanitizers, with 8 of 10 planted faults seen. The other two only take the slow path and change no byte.
- **All 200 start files of edition 3**, both builds, both observers, under the sanitizers (800 runs): 716 equal to the evaluator, 8 refused by both, 72 without an image because of rules, 4 at the depth limit as before the patch. No report from a sanitizer.
- **To correct:** `end - first` is a pointer difference, which the repository's own source scan reports (0 findings before, 1 after). That scan is a hint, not the decision. The comment calls itself a scratch trial.
- **A gap in our tests:** no program of edition 2 or 3 can reach the escapes, since labels with escapes are refused earlier. A wrong list of escapes would pass every check of edition 3. So the patch needs a test of the function itself, or a start of edition 1.
- Storage requests keep their number and order for labels up to 256 bytes; longer ones can skip a step.
- No digest in the repository needs a change.

Measured again, on a quiet machine, 120 alternating rounds (`0309/timing-quiet.out`):

| Start | Author, wall time | Here, wall time, median (middle half) | Here, instructions |
|---|---:|---:|---:|
| chain-512 | 14.0 % less | 10.3 % less (7 to 15) | 21.0 % less |
| live-128 | 11.9 % less | 4.7 % less (0 to 9) | 12.3 % less |

So the saving is real, but in time it is smaller here than the author measured.

## 4. 0311: the page as a newcomer

- All outputs and prices are right: 14 of 14 runs match, and our own sums agree for all seven programs.
- **It fails** at the installer here, because this machine's network refuses one download. That isn't the page's fault, but a second try is refused without explanation. It also fails at the command `python`, which a stock Ubuntu doesn't have.
- **It asks too much:** building OCaml, GMP, m4 and Zarith from source. The installed OCaml 4.14.1 is enough, and the evaluator uses none of the other three.
- **It hides refusals:** for four natural mistakes the learner sees only "not a whole record", although Loom gives the reason.
- **Too late or never:** observer, commit, width, and the price formula for `add`. The first program comes at line 65.
- **Imprecise:** line 5 (construction is also paid when the value exists already), line 180 (the reads are paid before `get`), line 191 (`case_of` needs `a3b-pair` too).
- **The playground is the better first page.** All seven programs run there with the same steps and prices. The page doesn't mention it.
- `0311/FIRST-PROGRAM-CORRECTED.md` does all this, and its 22 commands run. It changes 157 of 247 lines, so it needs a reader of its own.

## 5. 0312: the bounds

- **Each rule is right**; the table is in `0312/REVIEW.md`. Loose places that the report doesn't list: `compare` when the widths may or may not be equal, rule heads that cover the values only together, and an analysis that doesn't narrow its subject.
- **No bound was broken:** 16,000 runs of 4,000 own programs, with nested tuples, cases, unions, wide numbers, and recursion over the input. For 4,000 more programs every one of 46,334 possible inputs was tried on our own model, 16,357 of them on the evaluator too.
- **No forged certificate with a false number was accepted.**
- **The caps fail:** a start of 3.7 KB that the evaluator runs in 0.02 s ends the calculator with a MemoryError, not with UNKNOWN. The time doubles with each `let` that pairs a value with itself.
- **Random tests say little here:** in all 3,000 random starts each ideal price is a single number, so no interval is tested. Only seven hand-made starts have a wider one.

**What a small checker must trust:**

| Part | Shared with the proposer |
|---|---|
| all of `bounds.py`, 213 lines: prices, matching, joins, reading of the pool, entry, grant | yes |
| `checker.py`, 37 lines: replay of the table and the falling ranks | no |
| that the evaluator admits the document for this observer | outside |
| for a definition alone, that the caller's domain holds the arguments | outside |
| Python and its JSON reader | yes |

Because the rules are shared, the checker noticed 0 of 8 faults that we planted in `bounds.py`; our own kernel noticed all 8. So "27 of 27 faults noticed by the checker" holds by construction. The 26 that also differ from real prices are true evidence.
It also says PASS for starts that never run, such as rules under `a3a-pair`. There even the lower bound is false, because nothing is paid.

## 6. 0313: the two checkers

- **Both proofs are right** (by reading, for all inputs): answer 1 means that the identity holds exactly, coefficient by coefficient. One easy lemma is missing: the answer is always 0 or 1.
- **One shape for each polynomial: yes.** Order, nonzero coefficients, reduced fractions, one zero and exact lengths are checked at every entry.
- **No wrong certificate was accepted:** 8,454 certificates, 0 disagreements with our own algebra (4,539 rightly accepted). When each of the 42 answers that can be reached in the checking functions was turned round, every change was noticed.
- **The six examples are true** by our own algebra, and hold the stated polynomials. The step from (1+x²)M ≥ 0 to M ≥ 0 is done by hand, as the text says.
- **Sources:** none of the five cited pages could be opened here. Titles and authors were confirmed by search, but theorem numbers and one quotation were not.
- **Correct:** "choose the flat list" rests on at most 2 terms for each operand. From 27 × 27 terms on, the nested form is cheaper for dense products (947,383 against 986,362 work). And 108 of the author's 110 wrong certificates vary two tiny examples.
- **Reach (INFERENCE):** comfortable up to about 20 terms for each factor. Beyond that the size of the record is the limit, about 4.3 KB for each event.

## 7. What I checked again myself

| Card | Checked | Result |
|---|---|---|
| 0304 | all 30 faults built again and run on the 52 and on our documents; the 11 copies by digest; the code around M093 | 13 of 30; the rest as stated |
| 0305 | another 300 pairs, seed 777 | 300 equal, digests as recorded |
| 0309 | both patches line by line; function test and source scan; the whole sanitizer run on all start files; timing in quiet | findings hold; time saving smaller than first measured |
| 0311 | own price sums for all seven programs; the interned 3 in list-add | right |
| 0312 | `bounds.py` read whole; 400 new programs; the forgeries; planted faults on 800 programs; the growing `let` | no bound broken; findings hold |
| 0313 | the Motzkin identity by a separate calculation; the walks of both checkers read; 70 changes of one number in its certificate; examples and growth | 0 accepted (55 answered 0, 15 refused as documents) |

Not repeated by me: the 97,310 cells of 0304, the 19,004 pairs of 0305, the 8,454 certificates of 0313, the 46,334 inputs of 0312, the repository's own checks on the patched copy of 0309, and the walk through the page of 0311.

Pinned inputs (from git), our base e674e4593585ad6bb6077faea7a2de9600e10587:
- dot/0304-faults-that-our-tests-miss: `dc8b2a647f93c895699a21bd10d88d8047c2d4e3`
- dot/0305-compiler-against-evaluator-at-random: `0753b4151fd06c497b1781f40e37aeb4cabde521`
- dot/0309-where-a-compiled-program-spends-its-time: `67e67815b6f256ba0f8b2b2222e354f878bc4341`
- dot/0311-your-first-loom-program: `d792b867b08b381315fa38de1f5d9bf52577144b`
- dot/0312-price-bounds-read-from-the-text: `f0bc65a2fb09acb9a92766ab4bcc01bba74addad`
- dot/0313-polynomial-identities-with-certificates: `a7a1544a3acd4916ce084b706a8111048a3ff4fe`

Lessons: a check that shares its author's faults, generator or rules looks stronger than it is (0304: 184 of 185 own faults, 13 of 30 of ours; 0312: 27 of 27, then 0 of 8). Freeze faults written by somebody else, and plant them in the shared part.
New ideas: aim random programs at a measured list of forms (`0305/forms.py`) instead of at more numbers; turn round each reachable answer of a checker as a standard test (`0313/attack.py`); run every command of a tutorial page by script (`0311/page_check.py`); in records, join neighbouring constant pieces of text as a next step after the patch (0309).
