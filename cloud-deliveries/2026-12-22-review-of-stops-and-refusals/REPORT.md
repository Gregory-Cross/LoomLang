# Review of five results on stops, refusals and offers: 0284, 0285, 0287, 0291, 0292

| Card | Subject | Verdict | Use it for | Correct first |
|---|---|---|---|---|
| 0287 | two hundred stops | **PASS WITH NITS** | stop tests of edition 3, now, for evaluator and compiled programs | nothing in the answers; the two models write failures and compound results in the wrong form |
| 0292 | stops in programs with rules | **PASS WITH NITS** | 5 of its 100 documents, with 7 new ones, as tests | its two models count visits wrongly: draw no new answers from them |
| 0285 | every refused document | **PASS WITH NITS** | refusal tests for the evaluator and for the compiler's reader | "every" is too much (17 refusal texts are missing, now supplied); one document is no document of the evaluator |
| 0291 | checking an offer quickly | **PASS WITH NITS**, don't install now | the proofs, and a finished answer for the day when offers come from strangers | say that it is slower on ordinary offers, and that its bound leaves out the reading of numerals |
| 0284 | width of a number | **PASS WITH NITS** as a design | the meaning, the theorems, the endings | the price: its reason is wrong, and the owner has to choose |

**No result is returned. All 498 documents of 0285, 0287 and 0292, and the 100 of 0292 without their stop, ran on the reference evaluator. One stated outcome differs, and it is one that the evaluator can't show. We found no fault of the evaluator.**
**Compiled programs of edition 3 now also run on Linux.** 215 of the 220 documents of 0287 give the evaluator's whole records, byte for byte. For 204 of them a loop by rules was first rewritten as an analysis (part 2).

**Still open**
1. *Owner (0284):* the price of `width`. After the present rule it is (a+u, u); the author proposes (1+u, u). Here a is the width of the number and u the width of a. For a number of 97 digits that is 104 work or 8. Lean (PROPOSED): (a+u, u), since edition 3 already charges `compare` on different widths a+b although no digit is read.
2. *Owner or Claude A (0285):* may `canonical` and `hash` hold other labels than K0 and H0? The evaluator takes any text, the compiled program refuses (a1_runtime.c:1787). The page only says "K0 and H0 are labels" (EDITION.md:11). Lean: say in E3-a that any other label is a document error, and let the evaluator check it.
3. *Claude A (0291):* two slower places than the one that 0291 cures: reading a long decimal numeral (m1_nat.c:32-40) and the plain list of numerals (a1_runtime.c:165-169). Lean: mend these, leave the index.
4. NOT RUN: programs with rules as compiled programs (not supported yet), the pinned Windows build, Lean, and the order in which owners are released at a stop, which no record of the evaluator shows.

**How it was done.** One reader for each card, apart from the others: expectations first (`EXPECTED.md`), then the claims, then own checks with planted faults. The authors' scripts were read, never run.
I then read each review, checked the decisive findings again, and ran the compiled programs myself (part 7). SOURCE = read or run here, INFERENCE = concluded, PROPOSED = advice. Details: `REVIEW.md` in the folder of each card.

## 1. What was run on the evaluator

SOURCE. The evaluator is built as in the earlier review (`shared/build_reference.sh`). The staged sources equal their locks, and the bound capture of suite b14 came out equal.

| Card | Documents | Outcome | Agrees with the author |
|---|---|---|---|
| 0285 | 178, exact bytes | 106 document errors, 25 reports of one fault, 30 with 2 faults, 3 with 3, 13 accepted, 1 below | 177 of 178, with every count and every cause |
| 0285, neighbours | 178 | all accepted | yes |
| 0287 | 220, and 26 programs without a stop | 200 stops, 5 returns, 15 refusals; 6,529 and 886 rows | yes, every row |
| 0292 | 100, and the same without a stop | 84 stops, 8 cuts of work, 8 of construction; 524 rows. Without: 60 returns, 20 failures, 12 and 8 cuts | yes, every row; of the second hundred only ending and row count were delivered |
| 0284 | none delivered; 5,178 own runs of the prices it relies on | | yes |
| 0291 | none delivered; 4,404 own offers | 1,923 accepted, 2,481 refused | same set as today's check |

Compared for each stop: cause, place, point, prefix, pair, W, C, paid events, the pair held and its one release, the sample, and the cuts of open subjects in order.

### Every difference, sorted

| Kind | What | Smallest document |
|---|---|---|
| author's error (0285) | `no-terminal-lf` is a fault of the image's frame; the evaluator has no such frame | the document itself |
| author's error (0292), in both models, in no answer | a visit is counted when the site is entered. CALL.md:3 counts "reaches of the event at that site" | `NestH` in `0292/OWN-DOCS.jsonl`: the evaluator stops at the inner tuple |
| author's error (0292), in both models, in no answer | a self jump inside a selected arm isn't handled | `JumpK`, same file |
| author's error (0287), in both models, in no answer | a failure lacks `payload`; a compound result is a list, not text | `NORULE-unscheduled` in `0287/GAP-DOCS.jsonl`; M192 without its stop |
| silence of the pages | labels other than K0 and H0: accepted by the evaluator, refused by the compiled program | `0285/smallest-labels-K0-H0.json` |
| silence of the pages | which of two document errors is named. A literal and a reserved label that both name nothing: the evaluator names the label first, the C text the literal. The reader in front hides it today | `0291/separators/reserved-before-literals.json` |
| silence of the pages, small | EDITION.md:3 says "reaches of one site". For a priced site it should say "of the event at one site" | `NestH` |
| possible fault of the evaluator | none | |

"Smallest" means the smallest we found, not proved.

## 2. Compiled programs (0287 and beyond)

SOURCE. The repository's emitter and C text are unchanged. Only the compiler (gcc 13 instead of the pinned one), two small headers for Windows calls and the start of a child are replaced: `shared/compiled/`.
First control: the repository's own check `e3_stops.py` passes here in full: 227 images, 11,061 runs with the frozen digests, and its 20 planted faults seen. This is a trial build: it grants no conformance.

| Compiled | Runs | Different from the evaluator |
|---|---:|---:|
| 0287: 11 documents as they are, 204 rewritten, both observers, both builds | 860 | 0 |
| every paid event of S01 (74) at all three points | 888 | 0 |
| 42 new stops that fill the author's gaps, and all 16 events of one of them | 360 | 0 |
| a site that is open twice, all points | 168 | 0 |
| 0284: 24 programs with naturals across a 32-bit limb, and all 20 events of one | 336 | 0 |
| the whole list of part 6, where the compiler takes the program | 194 | 2: the one label document, under both observers |
| 0285: 485 pairs of document and observer (by its reader) | 485 | 2 labels; 3 documents have rules |

*Rewritten:* S01 to S10 hold a loop by rules, which the compiler doesn't take yet. The loop has two heads, `order` number 1 and a general one. We wrote this choice as an analysis: one more read in each turn, every other place unchanged. So these runs test the compiled stops, not the author's exact documents; those were run on the evaluator.
The five documents of S21 to S25 wait for rules. The 15 false targets are refused on both sides.
Planted: "the cause is the tool's own", "the visit is not asked for" and "the hold is not a boundary" in the C text; each was seen.

## 3. 0291: the quick check of an offer

- **Is it right?** Yes, SOURCE. On 17,148,655 offers today's check, the new one and an independent slow one agree in cause, first fault and place. That includes all offers of up to 2 entries and, within stated bounds, all of 3 and 4. The proofs hold.
- **Does it refuse exactly the same?** Yes, also on 500,000 whole starts and with each storage request refused.
- **What does it save?** Nothing on ordinary offers. It is 1.4 to 8 times slower, and wins only from about 128 labels that all collide in today's table.

| Whole check of an offer | today | new |
|---|---:|---:|
| 10 numerals | 1.0 us | 1.5 us |
| 1,000 numerals | 72 us | 434 us |
| 100,000 numerals | 10.9 ms | 56.3 ms |
| 4,096 colliding labels | 18.5 ms | 1.7 ms |

- **What costs more, in both.** I measured it on a real compiled program (`shared/compiled/timing_0291.out`). One numeral of 50,000 digits takes 0.49 s and one of 100,000 digits 2.0 s: four times the time for twice the digits, and an offer may hold 8,000,000 bytes. With 100,000 numerals in the offer each sum costs about 0.8 ms more.
- **Wrong versions.** 44 were made: 39 change an answer, and `0291/REVIEW.md` lists the smallest offer found for each. The most useful: `a=1, b=2^32` (only the hash compared), `a=(), b=(a)` (arity ignored), `a=0, b=(a,a), c=(a,b)` (last slot ignored) and `a=0, b=0, c=(c)` (contents compared after the walk). No small offer shows a tree that never balances: that takes 133 sorted labels.

## 4. 0284: the theorems and the runtime

SOURCE. All are right: width is defined and unique (with width 1 for zero as a clause of its own), the invoice, the digit equation, the lowest digit by x XOR (x-1), the singleton, the walk sums and the thresholds. The table in `0284/REVIEW.md` has each in exact form, with its check.
Three limits:
- The lowest-digit formula needs a guard at zero: 0 and 2 both give 1.
- "At no density is the mask walk cheaper" holds for walks that take members out by arithmetic. A literal table read with `get` is cheaper from the mask 1 on (20 against 23 work), in edition 3 as it is.
- The Lean text proves nothing about width: its two proved statements return their own premises.

**Where the runtime relies on a width.** It stores the width beside each natural (a1.h:40) and trusts it in the price (a1_nat.c:7-28), the size pass (49-68), the comparison (42-47) and in compare (a1_order.h:77-86). The code justifies this at every place where a natural is made, with one exception. `read_natural` (a1_runtime.c:343-349) doesn't check that the highest digit is 1. It relies on another file, `compiler/m2/integration/child.c:433-440`. That is right today; a second way in would have to repeat the check.

The start folders of the edition hold no natural wider than 8 digits (`0284/frozen_widths.out`). The 24 programs supplied here fill that gap.

## 5. 0285, 0287 and 0292: what the sets lack

- **0285.** All 21 causes of the edition's table occur. The claim that nine of them can never stand alone on `a3a-pair` is right; on `a3b-pair` each does. A search over 15,670 changed starts found no disagreement between evaluator and compiled program but the labels.
- **0287.** 184 of the 200 stops lie in one shape of program; 105 differ by shape, place and point. Both gaps that the author names are filled: later visits, and a callee stopped below an open subject.
- **0292.** The 100 documents are 14 programs. In none of the stopped runs is a head rejected. Filled: a rejected head, a stop in a selected arm, after some bindings, and in the argument of a call in an open subject.
- **Short grant at the asked point** (0292 left it open for sums; EDITION.md:53 and 55 settle it): stop before the quote, then work, then construction, then the hold. The evaluator does this.
- **No matching rule at the asked call:** always a stop, at all three points, never a failure, also after the Commit.

## 6. Documents worth keeping

`keep/LIST.md`: 352 documents with ending, result, W, C, paid events and place. `keep/KEEP-ALL-01..03.jsonl` has the documents themselves and the digests of both observers' output. All were measured again for this list; none differs from its card's own numbers, and a planted wrong price is reported.

| From | Kept | What |
|---|---:|---|
| 0285 | 149 | refusals not yet in `byte-cases.json`; 51 of them are also in `e3_offer.py` |
| 0287 | 136 | one stop for each paid event, point, first or later visit, open subject; and the new ones |
| 0291 | 31 | offers that separate wrong checks |
| 0284 | 24 | wide naturals |
| 0292 | 12 | rules |

Three cautions. Refusal messages pin this evaluator, not the edition: compare two readers by "document error" alone. Keep `label-not-digest` out until open point 2 is settled. PROPOSED: for stops a sweep of a few programs at every paid event is worth more than single documents; `e3_stops.py` does this already, so give it `OPEN1` to `OPEN4`, and with rules `NestH`, `JumpK` and `RejectQ`.

## 7. What I checked again myself

| Card | Checked | Result |
|---|---|---|
| all | the 352 kept documents run again; every one the compiler takes, compiled | agrees, but for the label |
| 0284 | the pricing rule against LENGTH.md:29 and BYTE-LENGTH.md:15; the check in child.c | finding holds |
| 0285 | the label document; its wide search with a planted fault (`shared/spread_0285-plant.out`), which its reader had not done | 117 differences seen, so the search can find |
| 0287 | the failure form against EDITION.md; whether its models share 0292's wrong visits | form is wrong; visits are right |
| 0292 | the visit rule in CALL.md, the models' lines, and the case in a compiled program | finding holds; evaluator and compiled program agree with the page |
| 0291 | the two slow places in the C text and on a real program | finding holds |

Not repeated by me: the 17 million offers, the 44 wrong versions, the 5,178 price runs and the C checks of 0284.
Overtaken: the reviews of 0284 and 0287 say that their compiled runs are NOT RUN; they are in part 2. A small thing seen on the way: a number as `batch` makes the compiler's reader end with a Python TypeError at `a1_emit.py:154`, not with a refusal of its own.

Pinned inputs (from git):
- dot/0284-width-of-a-number: `cf475a132233a338f8f3a00d72063bacfe63808d`
- dot/0285-every-refused-document: `799830b37b36dbf6961a511c9f08ac1912cfd85c`
- dot/0287-two-hundred-stops: `cfc2e1886703958894101b27d2ada0731dcc7338`
- dot/0291-checking-an-offer-quickly: `839e928df98c5506915cc43f535c39d78c8ad931`
- dot/0292-stops-in-programs-with-rules: `38b511141ecc8603840b281e07370c039153e685`

Lessons: two models by one author that agree show only that they share a reading (0292: visits); the case that separates the readings must be written on purpose. And before curing the slow place that a card names, time the whole path: here two others cost more.
New ideas: build and compare compiled programs on Linux with two small headers, so that every review can run them without the PC (`shared/compiled`); rewrite a two-head loop by rules as an analysis to use rule documents before the compiler takes rules; a planted search (one change at a time in a few starts, evaluator beside compiled program) as a standing check of the two readers.
