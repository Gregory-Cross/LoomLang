# Primes below N, the largest flow, the shelf for edition 4: first reading

## Verdicts

| | Verdict |
|---|---|
| **A**, primes below N | **Right, and proved as one would ask.** On the shelf, but in a shorter form that I wrote and proved: the sieve as taught, 5 definitions in place of 10, a half to a third of the work from N = 1,000 on. A's comparison isn't fair: a program for edition 3 pays **15 times less** work at N = 1,000. What edition 4 gains is the record: 3,051 lines against 67,174. |
| **B**, the largest flow | **Right and proved, in one direction. Not on the shelf.** Edition 4 gives it nothing: the same check for edition 3 costs about half the work and half the lines. |
| **C**, four programs written anew | **All answers and prices confirmed. One of four goes on the shelf: 10**, as a second program beside the old one. 08 is there already: it is program 16. 03 and 12 stay as they are. |

**B's old check** fails because of the base, not the proof. On the joined base B builds unchanged ([03-proofs.md](03-proofs.md)).

## Still open

1. **Owner:** does the new front page go in (`patches/after-17/03`)?
2. **A reader for my lines**, listed at the end.
3. **B's theorem has no other direction:** nothing says that a right certificate gets the yes. Only needed if B is taken after all.
4. **Program 12 on edition 4 has no proof.** With coefficients 40 binary digits longer it saves 70 % of the work, on the shelf's inputs 7 to 14 %. Worth a second program once the proof of edition 3 has been carried over.
5. **The program for edition 3 beside 18 is tested, not proved** (every N from 0 to 130, and larger ones). Its page doesn't claim more.
6. NOT RUN: Windows, the browser, `compiler/check_pins.py`, C's 4,000 drawn pairs, C's ten unchanged programs.

## Reasons

**A.** My own mathematics, written before any report, agrees with the program: p·p < N is the exact end, also at squares of primes; N = 0, 1, 2 give 0; striking from 2p is right but more than needed. Its proof of the counting by neighbouring fields is good, and I kept it. The numbers, five programs at five sizes: [02-numbers.md](02-numbers.md).

**B.** What it teaches is beautiful: a cut shows that no flow is larger. But 09 already has a certificate of that kind, and the matching program that is being written anew has the same idea with less to explain. A visitor would meet a six-part input and a yes that is a bare 1. The mathematics in `Math.lean` uses no Loom and is worth keeping.

**C, one by one.** Compared by a script, apart from names and from definitions that nobody calls (`tools/same.py`):

- **08 is, call for call, program 16 of `good-for` and `data/08` of the proofs**, and **10 is `data/10`**. So the proofs for edition 4 do speak of C's programs. C's files carry five and one definitions that nobody calls; I took `data/10` itself.
- **03 stays.** The page is about a definition that calls itself. The new program is a formula and calls nothing of its own.
- **10 as a second program, not a new entry in the table:** same question, same page, same inputs. The visitor sees 5,445 and 2,355 side by side.
- C's first corrected rule holds: a program saves at most what its replaced parts cost. My runs of 12 show both ends.

**Planted changes.** Five each in A and B, every proof still building: the delivered checks notice 2 of 10, my pins 10 of 10. The other eight empty a word or narrow a theorem unseen.

**Finding one's way.** Not by number: by what a visitor wants to see. Begin with three, then four rows: how the language works, an answer computed, a claim checked, what edition 4 changes. The folders keep their numbers. Text: [front-page.md](front-page.md).

## Installing (PROPOSED)

`git apply --index`, in this order; messages in `patches/messages.txt`, digests in `patches/SHA256SUMS`.

- After programs 16 and 17 of `good-for`: `after-17/01`, `02`, and `03` if the owner says yes. Without them: `on-base/01`, `02`.
- After those and after `e4/` of `proofs-joined`: `proofs-18.patch`.
- `after-17/01` lets a row of the catalogue name a folder in a folder, for second programs: three small changes in `run.py`.

Tested: both orders give the same `reference/lean`; `run.py all` 40 of 40 MATCH (36 of 36 without 16 and 17); `check_pages.py` 116 as printed, 0 not, before the proofs patch adds its one paragraph to the page of 18.

## Checks

| | Result |
|---|---|
| A and B as delivered, on the joined base, from nothing | built; only `propext`, `Classical.choice`, `Quot.sound`; `leanchecker` passed |
| the folder of proofs with program 18, `check.py --fresh`, one thread | passed, 8 min 29 s; 63 files read again by the kernel |
| faults planted in the proof of 18 | 5 of 5 noticed. The folder's other 28 were not run again |
| pages of 18 and 10, front page | two fresh readers, one after the other. Both understood what a yes and a no mean. I mended what they stumbled on; nobody new has read the last changes, nor the paragraph on the proof |

The page readers were subagents, all judgments are mine. `01-first-reading.md` was pushed before I opened a report. One line of it was wrong: B's program answers `option.0(⟨⟩)`, not 0, to some wrong shapes.

## My lines, which need another reader

- `proofs-18.patch`: `Sieve.lean` (170 lines), `Proved.lean` (111), the lines on 18 in `Audit.lean`, `check.py` and the README. `Mask.lean` and `Fields.lean` are A's but for names.
- The two programs of 18, and all pages in `patches/`.
- `run.py`, three changes.
- `tools/flow3.py`, the rival of B: 120 random questions, no proof.

Lessons: before measuring a program written anew, compare it by script with those that are proved or on the shelf already; two of C's four were there, and no report said so.
New ideas: PROPOSED · `tools/same.py` in the shelf's checks, to say which programs are the same but for names (examples/) · pins that unfold every word for each proved program, as `pins/` does for A and B (reference/lean/E4-shelf/checks) · for each new program of edition 4, a rival for edition 3 with chains of cases, written before the report is (cards)
