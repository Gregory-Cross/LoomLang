# Review of result 0331: two checkers for bounds on the price of a Loom program

**Verdict: PASS WITH NITS.** No false bound was accepted by either checker. "Two kernels" is justified for the price rules. It isn't "two independent checkers" from the document to the verdict: both see the document through one reader, and a planted fault there was seen by neither.

Words. The *price* of a run is (W, C, E): work paid, construction paid, number of paid events. A *bound* is a box, low and high for each place. A *proof* is a finite table: one row for each definition and shape of arguments, with a rank, the possible results and a box. A *kernel* computes a row again from the program. A *checker* is a kernel with the shared reader and a loop over the table. SOURCE, INFERENCE and PROPOSED as in AGENTS.md.

## Faults, all small

1. `REPORT.md:3` says that all runs match an "independent concrete peer model". SOURCE: that model is `run` in `final/kernel_b.py:33-87`. It uses kernel B's own `tariff`, `bits` and `pool_value` (`:9-31`). So the model can't testify against kernel B. The evaluator can, and does; the result doesn't depend on the model.
2. `REPORT.md:15`, `controls.py`: the control "reserved parameter" doesn't test what it names. Both makers refuse it because its locals still read `main.p`. With the locals renamed the evaluator refuses the document and both checkers say CONDITIONAL (`extra.out`). The condition covers this; the control gives a false comfort.
3. `final/guard_io.py:97`: a choice declared with count 0 is REFUSED. The edition admits it (E3-d) and the evaluator runs it. `final/guard_io.py:23`: a number with more than about 4300 decimal digits is REFUSED, because Python itself stops there. Both should be a bound or UNKNOWN: `FORMAT.md` keeps REFUSED for invalid evidence. No wrong bound arises.
4. `REPORT.md:14` "transport ≤1MiB": the limit is 1,000,000 bytes, and a second limit on strings (`final/guard_io.py:29,49`) stops a document at about 100,000 characters. 99,000 passed, 101,000 gave UNKNOWN. Not stated in `FORMAT.md`.
5. `final/safe_cli.py:10`: a missing document file ends in a Python error with exit 1, not in one of the three answers. No patch.

`0331.patch` corrects the texts (1, 2, 4, and the variety of the programs). `0331-guard.patch` corrects 3; with it only those two border cases change and the 24 false claims stay refused. Both pass `git apply --check`. The package's digest files must then be made again.

## Is it right?

**Rules.** I compared both tariffs with `EDITION.md:27-51`, line by line; all rows agree. `rows_check.py` has a third tariff typed from the page. It tried every pair of intervals with ends 0 to 7, tuples and cases, and 4000 random wide pairs for each arithmetic rule. No box missed a value. A is wider than needed for 440 of 1296 compare boxes, B for none: the author's numbers. With my own tariff one unit off for compare, the test reported misses. (For wide pairs only sampled values were tried; "wider" there is an upper count.)

**Table argument.** A row is accepted only if every row it uses was accepted before it. This already excludes circles. The rank test repeats it: with the test removed, no false claim got through. The argument by induction in `RULES-AND-PROOF.md` is sound. It also proves that an uncut run ends.

**Cut runs.** If the grant may be too small or the schedule may stop the run, both take low = (0,0,0) and high = the smaller of grant and box. This is sound and coarse.

**Wrong bounds by hand** (`wrong_bounds.out`). 24 claims, each shown false by a run on the evaluator: lower too high, upper too low, inner row lowered with all that depends on it, wrong width, missing branch, wrong digest, proof of another program (also with the digest replaced), another input, a call without end with rows that use themselves or have equal rank, a loop with the bound of a shorter one, a missing row, a rank that doesn't fall, a row twice, two rows for one key, a cut run with the full lower bound, empty price vectors. Both refuse all 24, each for the fitting reason. An inner row wrong under a right top line is refused too. Rows in another order are accepted, as they should be.

**Search for accepted false claims** (`false_claims.out`). 360 random programs of mine; every number changed by one, every shape or row dropped or doubled, every outcome removed, and "adapted" lies where a price is moved in a row, in all rows above and in the top line. 10,538 claims were false for a run; both refuse all. Half fail already as an inverted interval; about 4000 reach the rules. 40,569 claims were still true for the runs tried; A accepts 1,767, B 8,170. When the row comparison in B is switched off, the search finds 319 accepted false claims in 30 programs.

**Own programs** (`random_programs.out`). 20,000 random programs over all forms: 14,834 return, 1,978 unmatched, 2,226 cut by work, 588 by construction, 374 stopped by the schedule. Both kernels gave a proof for each. 40,000 bounds judged, 0 false. 9,354 are true intervals; those of A's proofs were tried again with other inputs of the same widths, 9,354 further runs, 0 false. B accepts all A's proofs; A refuses 48 of B's, since A wants its own row exactly. A bound narrowed by one is reported at once.

## Is "two kernels" justified?

Yes, for the rules. SOURCE: neither kernel imports the other; each has its own tariff, order of evaluation, matching and cut rule. B loops over pairs of widths, A uses ends of intervals. INFERENCE: the syntax trees of the matching functions have a likeness of 0.2 to 0.6 (`shared_code.out`).

What they share:
- the reader `loads`, the limits, the check of shapes, prices, digest, declarations and premises (`final/guard_io.py`);
- the loop over the table: `checker_a.py` and `checker_b.py` have 16 of 29 lines word for word;
- the cap counter (`charge_shape`, `cost`: the same function twice) and the numbers of all caps;
- the idea: intervals of naturals, tuple and case shapes, the input known only by its widths, one box for each outcome, the cut rule;
- the edition as read by its authors, Python, and the assumption of admission.

Faults planted one at a time (`plants.out`; 500 random and 4 aimed programs, and the hand-made claims):

| Place | Faults | Result |
|---|---|---|
| kernel A | 14 | each noticed by B |
| kernel B | 14 | each noticed by A |
| wrapper of one checker | 8 | 5 let false claims through there and the other checker refused them; 3 change nothing: both rank tests, and A's comparison of inner rows, since A goes on with its own row |
| shared reader of the document (W, C, schedule, numbers) | 4 | false bounds accepted by both; seen by neither |
| shared check of the proof | 5 | digest, double row, double member, first shape only: nothing false got through; price vectors of any length: B accepts a false claim, A refuses |
| the same misreading in both kernels | 4 | three give false bounds accepted by both; compare without 2m gives false bounds, but no single proof passed both |

Two notes. Random programs alone missed three of the kernel faults (a head that is only possible, a failure in an operand, a missing unmatched outcome) as false claims; the four aimed programs show them. The digest isn't what stops a foreign proof: each row is computed again from the document given.

To trust the reader less, a second reader written separately would be the first step (PROPOSED). The full check that a document is admitted belongs to the same step.

## Does the text promise more than it proves?

Mostly no. "Conditional" is stated at the top, in the format and in every answer. It matters: both checkers say CONDITIONAL for documents that the evaluator refuses, among them a missing branch, an analysis as operand of add, a false width, a second label for one value, UTF-16, an escape (`edges.out`). For such documents the bound says nothing.

"SEALED" means only that the author's files are fixed. It isn't an acceptance. The separate reader is a second lane of the same author, and the text says so.

**The 10,000 programs aren't diverse**, and the text says so in part. INFERENCE: without the numbers they are 21 programs. Without the extra literal that makes them differ, 7,790 starts differ. Counting (form, bound, price) there are 2,121 kinds; the shape "list" has 4, "kind" 13. For 6,782 the box is a single point and 3,218 are intervals. My 20,000 programs fill this gap.

**Recount.** The programs exist only as a Python constructor. I wrote my own (`ten_shapes.py`); all 10,000 digests agree with the delivered rows, so the programs are the same. From the rows I get the report's numbers: 8,792 / 223 / 495 / 490; 6,782 exact; 7,814 and 7,815 upper ends; 6,780 of 8,792 widths; excess 49,908 and 49,331; 5,081; 1,498; 651; 89/4, 11, 4/3; 112 refusals, all compare; 35,022 for the cut shape; the three named examples. No difference.

**Runs again.** 527 programs (every 19th, all ten shapes) on the evaluator: same price, ending and width as delivered, 527 of 527 inside both boxes, both proofs with the delivered digest.

**The lean rule at the end** (follow the remaining grant event by event) is proposed, not proved there. I computed it for the 1000 cut programs: 989 boxes become exact, none is false, the excess of the upper work falls from 35,022 to 100 (`extra.out`). So the direction is right for this simple shape. The general rule needs its own proof: "excludes" must mean that the largest possible remainder is below the smallest possible request.

## Outside the fragment, and caps

`edges.out`: no wrong bound. UNKNOWN for a call without end, f(n)=f(n+1), a count down from 300, a chain of 31 cases or more, numbers above 1024 bits. Programs under a3a-pair are REFUSED, as announced. So bounds for loops exist only for small, fixed inputs. A chain of 29 worked, one of 31 did not. One proof by B of 70 nested additions is UNKNOWN for A.

`caps.out`: 26 nasty documents and proofs through `safe_cli.py` with 1.2 GB and 60 s. Each ended in at most 1.4 s (a few runs) with less than 30 MB: doubled tuples 2^60, 3000 doubled pool entries, Ackermann on chains, compares over 1000 widths, 2^18 calls, 5000 arguments, 5 million brackets, a number of 900,000 digits. The caps really cap. There is no clock in the checker; the time follows from the step limits.

## Can we use it?

Yes: as a tool that gives bounds on the price for one start, conditional on admission. Run the evaluator's admission or an equal check first; without it a CONDITIONAL is no statement about the document. Take A and B together only as a double check of the rules. Use the box of a cut run as a rough upper bound only. Corrections before use: none is blocking; the patches are advisable.

## NOT RUN

The author's controls, campaign, model, statistics and reader scripts. A comparison of `kernel_b.py` with the earlier reviewer's file (its commit isn't in this clone), so "written by a peer" is SOURCE only. The other 9,473 runs. Observer linked-exact. Python 3.12 (used: 3.13). Compiled programs.

Repeat: set `REF` (evaluator) and `FINAL` (the folder final/), then run the scripts; `delivered_rows.py` and `extra.py` take the delivery folder, `plants.py` and `caps.py` a work folder.
