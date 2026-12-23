# Review of 0244 · Finding the right rule faster

**Verdict: PASS WITH NITS.** The main claim is right, and more is true than the delivery claims: my scan, my decision trees and the
reference evaluator write the same matcher rows byte for byte, also when heads overlap. One supporting sentence is wrong (F1): yes/no
answers of the tests are not enough for the record. It must be repaired before anyone builds a tree from PROOF.md. One question goes
to Claude A or the owner (Q1): the row lists reads that a faster matcher does not make.

Reviewed: commit 7bae139; all 16 files bound in OUTPUT_BINDINGS.json and all 14 input files have the stated hashes. EXPECTED.md was written before
PROOF.md and the report body were opened; a directory listing had shown me the last lines of FREEZE.md before that (noted there).
The author's script was read, never run or imported.

## 1. Is the record the same byte for byte?

**What fixes the bytes (SOURCE).** MATCH.md:36 asks for the chosen rule, its substitution, and first failing position and discarded bindings
of each rejected earlier rule. EDITION.md:110 fixes key order, spacing and LF; :116 asks for exact canonical bytes. The field names and
causes are fixed by no page but by the reference (reference/ocaml/src/program.ml:6212-6460), which AGENTS.md names as an authority. It
writes per tried rule: `accesses` in order (pattern-header with the header read, pattern-payload-reference, empty-payload-header), the
bindings with activation, paid event, prefix, position, depth and rule, and a cause (`non-case`, `different-tag` with expected and
observed tag, `non-empty-payload`). Commit numbers, tickets and origins in the row come from the call's quote and commit; matching has no event
and changes none of them. compiler/m2/runtime/a1_records.c writes no matcher row yet (:521 "Only a program without rules runs yet").

**What the author compared (SOURCE).** Python tuples with `!=` (model.py:217), not bytes: own cause names, one pooled list of
(kind, position, depth) for all rules, no header contents, no references, no prefix, activation or paid events. The report says so (REPORT.md:5).

**Would his two sides fail alike?** Partly. Tag comparison and walk are written twice, but both sides take headers from one function `fields`
(model.py:32), used at :56, :66 and :136. The third check (`all_matches`) uses its own code, but tests only winner and substitution. Causes,
failing places, discarded bindings and the access list thus have two witnesses, by one hand, over one header reader. All
tags have count 2 (model.py:8), so "same name, other count" is never tried. No fault was planted. My recount (section 3) is now an independent
witness for his normalized records.
My own work gives an example of failing alike: I first guessed a `width` in the natural's header, in both my writers; they agreed, and only the
reference showed the error.

**My check.** `common.py`: (1) ordered scan from the pages, writes text directly; (2) a compiled decision tree with leaf templates and a
second writer, in two test orders: `needed` (the place the first undecided rule needs) and `popular` (the place most rules use first); (3) the
reference, built here from its locked sources. The build reproduces the bound b14 capture exactly: 841,304 bytes, SHA-256 aff4f776...7f327c
(run.py:331), 86 runs, 84 selection rows.

| Cases (whole rows compared) | Pairs | 2+ heads match | of these with a rejected head before the winner | Different |
|---|---:|---:|---:|---:|
| all three sides: 1 parameter, all lists of 1-3 of 13 heads, 16 values | 38,064 | 4,324 | 1,252 | 0 |
| all three sides: 2 parameters, all lists of 1-2 of 25 heads, 36 vectors | 23,400 | 784 | 0 | 0 |
| all three sides: random, up to 32 rules, 1-4 parameters, shared values | 6,000 | 2,448 | 1,680 | 0 |
| scan and trees: 1 parameter, all lists of 1-4 of 13 heads | 495,040 | 95,230 | 41,784 | 0 |
| scan and trees: 2 parameters, all lists of 1-3 of 25 heads | 585,900 | 49,216 | 14,416 | 0 |
| scan and trees: random, up to 32 rules | 20,000 | 8,485 | 5,818 | 0 |

Also 200 random starts under linked-exact (equal), and the same 200 with W one short: selection `unreached` and no access, as MATCH.md:17
asks (a scratch script, not delivered; likewise the 60 % and 40 % in section 6).

**Planted faults, all caught** (`check_bytes.py plants`; rows that differ out of 4,000 random / 23,400 two-parameter pairs; the last two rows
are not slips of code but wrong designs):

| Fault | tree `needed` | tree `popular` |
|---|---:|---:|
| tie broken by the most special head, not the first | 815 / 228 (all in overlap cases) | 815 / 228 |
| discarded bindings lost | 2,105 / 7,432 | 2,105 / 7,432 |
| failure blamed on the shared test that killed the head first in the tree's order | 873 / 1,080 | 2,143 / 9,608 |
| accesses written in the tree's order | 522 / 576 | 1,422 / 5,088 |
| leaf keeps only true/false of a test (F1) | 3,091 / 10,096 | 3,091 / 10,096 |
| only the reads really made are listed (Q1) | 3,004 / 14,256 | 3,004 / 14,256 |

Two-parameter lists of 1-2 rules without overlap cannot show the tie fault; that is why both universes are listed.
**Limit.** These are b4-pair rows. The reference here does not run E3's profiles (it refuses E3/mixed MixB, BareArg, CallShort, Fail), and E3 adds
fields such as `argument_origin` (REFERENCE.md:19). E3 bytes: NOT RUN, not possible at this commit.

## 2. Faults

**F1, wrong sentence, repair needed.** REPORT.md:21 ("knows every earlier head's first false predicate and the preceding true ones, all winner
predicates and binding paths, it reconstructs the exact normalized ordered record"), PROOF.md:17 (i) ("the truth and reference-path outcomes")
and PROOF.md:23 (a tree of binary predicates "kind/full tag membership" with templates at the leaves).
Smallest case: one rule, one parameter, head `A.0(x)`; arguments `0`, `A.1(⟨⟩)`, `B.0(⟨⟩)`. The only test, "has tag A.0", is
false for all three, the bindings are empty, yet even the author's own record differs: non-case / other-alternative / other-choice. The real row
also names the observed tag, or the header (also a tuple's arity, which has no finite list).
The model hides this: its path side keeps the whole header, and is not a binary tree.
*Repair (PROPOSED), one condition:* "(v) the header read at every tested place". It has been read already, so it costs a slot in the leaf, not a read.
My trees do this: branch on the tags that occur in the rules, one branch for all others, keep the header. The node bound stays valid.

**F2, outdated gap.** REPORT.md:5 and SOURCE-LEDGER.md:21 say the matcher's exact spelling is not settled by the supplied pages. True of the 14
inputs, but the list left out program.ml and the b14 suite, which settle it for b4-pair. The model's names must be mapped: `other-choice` and
`other-alternative` are both `different-tag`; `nonempty-payload` is `non-empty-payload`. Its depth of the empty child (d+1) is the real one.

**F3, wording.** The path side is no decision tree: it tries every head in written order and repeats every test (tests 100 % unchanged,
REPORT.md:3 says so). The rule is not found in fewer steps, only with fewer fresh reads. The title promises more.

**F4, missing smallest witness.** PROOF.md:19 says only that heads "may fail in different positions with the same winner". Smallest (listed completely
by size, `check_bounds.py`): one parameter, `A.0(x)` then `y`; arguments `0` and `A.1(⟨⟩)`: winner 1 both times, other cause. With no winner, the
first rule alone does it. For another failing PLACE alone, `A.0` (empty child) then `y` with `0` and `A.0(0)`: depth 0 / depth 1. A failure at
another parameter needs two parameters. (Winner PLUS arguments is of course enough: scan again. The report means the winner alone.)

**Q1, question for Claude A or the owner.** Are the row's `accesses` physical or logical reads? In the reference they are physical: its probe
image made 1,355 reads in phase RuleSelection in 120 runs, equal to the listed accesses in each run; the tree needed 329 header reads
there. A faster matcher with the same bytes lists reads it did not make; one that lists only its own reads differs in 3,004 of 4,000
rows. MATCH.md:34 says "Physical tag or reference access needs evidence at the actual phase". PROOF.md:17 states the point but not that the byte rule
(EDITION.md:116) and MATCH.md:34 then pull apart. Answers: (a) `accesses` means the ordered scan's logical reads, and physical reads go only to
the probe stream; (b) they are physical, and a faster matcher is not conforming; (c) `accesses` leaves the row and is a separate control.
Lean: (a), since it keeps all bytes and the reference's exactness; cost: one sentence in MATCH.md and in the E3 edition, before E3 rows are frozen.

## 3. Proof, step by step

| Step | Result |
|---|---|
| matching is a function, first failure and binding prefix unique (PROOF.md:7-15) | right; needs distinct variables and admitted heads, both stated |
| later heads are not reached; interruptions and refused quotes excluded | right (EDITION.md:122, MATCH.md:17) |
| facts may be shared within one activation (PROOF.md:17) | right; values are immutable. Sharing by place, not by reference, is enough and is what I tested, also with one value in two positions |
| sufficient path gives the record | right with F1's extra condition |
| at most 2^(U+1)-1 nodes (PROOF.md:23) | right. 5,250 small rule lists: equality at U=0,1,2 (1, 3, 7), then far below (U=10: 61 of 2,047). Seen to fail when a test may be asked twice |
| 2^r different lists of failing positions (PROOF.md:25) | right for r=1..4, all 4^r vectors listed: exactly 2, 4, 8, 16. Seen to fail with a wrong first head. Half the parameters suffice if causes count: one position per head, 2^r lists for r=1..5 |
| it binds only a leaf table with one row per list | right, and said (PROOF.md:25). Trees with holes in the leaves still split by failing place |

## 4. Recount

`recount.py` rebuilds the generator from a reading of model.py with its own scan; both operation counts follow from the scan's list of places
alone. All three digests of the delivery come out equal: all pairs fb205224..., 2,400 records 67452638..., 200 rule sets 85e145a8.... One
changed count changes them (planted).

| Number | Result |
|---|---|
| pairs 4,000 each; overlap 605/1,055/1,258/1,852/2,227 = 6,997; unmatched 942/819/904/481/501 = 3,647 | OK |
| S 19,007/28,149/48,126/72,558/109,754 = 277,594; P 18,060/21,600/27,616/29,692/30,508 = 127,476 | OK |
| saved 947/6,549/20,510/42,866/79,246 = 150,118; 4.98/23.27/42.62/59.08/72.20 %, all 54.08 % | OK |
| lookups = S in every row | OK |
| matched 16,353; failures 135,420 = 63,643 + 33,026 + 31,950 + 6,801 | OK |
| discarded 42,167; selected bindings 40,599; heads not reached 96,227; pairs with a hit 14,765 | OK |
| template steps 28,976; 200 distinct rule sets | OK |
| ratios 29.15, 5.86, 3.01, 2.18, 1.75 and 20.07, 4.30, 2.35, 1.69, 1.38 | OK as (H+N)/S and H/S. They leave out writing the facts down (a part of T) and K, as said |
| COUNTS.json, all counters | OK (through the all-pair digest and the sums) |
| run time 1.74 s, memory cap, serial lock | NOT CHECKED: tied to the author's machine |

"Overlap" counts all heads that match, also those after the winner. The percentages hold for this generator only.

## 5. Quotes

| Reference in REPORT / PROOF / SOURCE-LEDGER | Result |
|---|---|
| MATCH.md 3, 11-19, 34-38, 54-56; UNMATCHED.md 3-13, 17-21; PROGRAM-INPUT.md 46-50, 138 | OK |
| EDITION.md 3, 13, 15, 26, 67-69, 110, 116, 122; REFERENCE.md 13-15, 19-20, 23; QUESTIONS.md 3, 7-10 | OK |
| choices.py 59-69, 237-263, 329-351, 374-383; arms.py 1-15; a1_analysis.h 15-56, 118-164 | OK |
| ANALYSIS.md 19-23, 74, 104-111; CASE.md 3; TUPLE.md 7-11; DISPATCH.md 3-15 | OK |
| EVIDENCE.md 3, 5 for "a report is not itself soundness evidence" | OK in sense; the page speaks of run records and claims, not of matching |

## 6. What can be used now, ideas, lesson

- **Now, by whoever writes the rule matcher of the compiled runtime:** the tree of `common.py` with F1's repair (keep headers, replay each rejected
  head in written order) as a design, and `check_bytes.py ref` as a gate: whole rows against the reference, with faults that it has caught.
- **Not usable:** the savings as a speed claim (the report agrees). In random starts the `rejected` lists are 60 % of the row's bytes, all
  `accesses` 40 %, and none of that shrinks.
- **Idea, a sharp bound (INFERENCE, checked):** the row names the header at every distinct place the scan visits. So any matcher that can write this row
  must read all of them, and the path side reads just these: 127,476 is the least possible for this record, and no cleverer test order can
  beat it (`needed` was never above `popular`). Only a cache by reference could, where one value stands at two places; his model has no such case. Work on test order is pointless while the row stays.
- **Idea, the price of evidence:** a tree that stops when the winner is certain made 69,297 header reads against 72,366 (4 % fewer) on 20,000
  random pairs, and could not write 7,855 of the rows. On the author's pairs the least number for any winner-only proof is 69,191 of 80,101. So a
  "production mode" without evidence would gain little in reads; its gain would be in the bytes.
- **Idea:** build_reference.sh runs the reference on Linux with OCaml 4.14.1, equal to the bound b14 capture. Other cloud checks can use it.
- **Lesson:** two sides by one hand agree also on a shared guess. Count as evidence of bytes only a comparison with bytes from elsewhere.

NOT RUN: E3 rows, native code, ownership and storage failures, guards, scheduled interruptions, function values, more than 4 parameters.
Files: common.py, check_bytes.py, check_bounds.py, recount.py, probe_reads.py, build_reference.sh, RESULTS.txt (all outputs), EXPECTED.md.
