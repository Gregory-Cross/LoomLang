# 0284 · Width of a number: independent review

**Verdict: PASS WITH NITS**, as a design proposal. Every number, table and theorem that we checked is right. Nothing here is a fault of the evaluator or of the runtime.
It is not ready to install: the price is an open owner decision, and the reason the author gives for it is wrong (F1).

**Use it for:** the meaning (width(0)=1, natural to natural), the exact endings, the invoice shape, the C helper as a description of the staging, the lowest-index identity, and the priced comparison of the two walks.
**Correct first:** F1 (price rule), F2 (reach of "no density"), F3 (premise on the stored width). F4 to F6 are small.

Words: bits(x) is the binary length with bits(0)=1. a=bits(x), u=bits(a). r. marks `compiler/m2/runtime/`.

## Findings

**F1 · The proposed rate departs from edition 3's rule for a natural argument. SOURCE for the rule, INFERENCE for the clash, PROPOSED for the remedy.**
- WIDTH.md takes (1+u, u) and calls it "analogous to LENGTH". LENGTH.md's quote is (a(t)+bits(j), bits(j)), where a(t) is the argument contribution. The 1 is there because a tuple contributes 1, not because a header is cheap to read. BYTE-LENGTH.md line 15 says the same for bytes.
- EDITION.md E3-b fixes h as "natural width or one on every tuple and every case". DESIGN.md §15.12: "For naturals use their digit counts". So the analogous row is (a+u, u). The author names it only as the "conservative alternative".
- The author's reason is that charging a "would destroy the cheap metadata distinction". Edition 3 already decides that the other way: `compare.different-width` reads no digit and still pays a+b (EDITION.md E3-b, r.a1_order.h:37-45). `length.wrong-kind` on a natural reads only its header and pays a+1.
- Smallest case where the two differ: x=2, 3 against 4. At 2^96: 8 against 104.
- No conclusion of the author turns on this. With (a+u, u) the XOR route is still cheaper than the shifting cursor on 127 of 255 masks and dearer on 128. Its total work goes from 36,738 to 36,985 (`model_check.out`).
- PROPOSED: put both rates to the owner as a choice, with (a+u, u) as the one that follows the present rule and (1+u, u) as a new exception for header queries. An exception would raise the same question for every row that only reads headers.

**F2 · "No density" holds for this walk, not for masks. SOURCE (evaluator), INFERENCE.**
- The sums and the proof for `walkMask` are right. They also give more: each binary natural row (add, sub, compare, and, xor, shift right) costs at least 17 work, and the list walk pays only 12 per member beyond the new cell, plus 2. So for k ≥ 1 every mask walk with at least one such row per member loses.
- A walk without such a row can win, in edition 3 today and without `width`. Take a literal table of 2^n entries, read entry x with one `get`, branch on the number of members, and form the new cells.
- Smallest document: mask 1, n=1: work 20 against 23 for the list walk, entry included; construction 5 for both; same new list (`small.out`). For n=8 it needs less work on 250 of 256 masks, the same on 1 and more on 5. All eight members: 137 against 172 without entry (`model_check.out`).
- Construction can't win if all k cells are formed anew: they cost 5k, which is all that the list walk pays.
- The table is admitted before entry and its size is not priced, so this is no advice for large n. It limits the sentence. PROPOSED text: "no density for a walk that takes members out one by one with arithmetic".

**F3 · The stored width exists. SOURCE.**
- WIDTH.md and REPORT.md leave open whether the runtime keeps an exact width. The author was not given a1_runtime.c. It does keep one: `size_t width` in r.a1.h:40, set at every place where a natural is made (table below). So the quote needs no digit and no top limb at that moment, and the "limits" paragraph can be closed for edition 3.
- The staging text already exists as `measure` (r.a1_runtime.c:1378-1407), which makes the natural of a tuple's arity. PROPOSED: an installer should use that route with the stored width and not add a second copy.

**F4 · The Lean text proves nothing about width. SOURCE, by reading; NOT RUN.** See below. The author says so in part. Don't cite it as a formal proof.

**F5 · Lowest index at zero.** index-low(0)=1 by the sentinel, and index-low(2)=1 as well. The answer alone does not separate them. The XOR route without its guard gives 0 at x=0, which is also the answer for x=1. The text asks for the guard. A row for index-low should return the admitted none at zero, or say who tests. PROPOSED.

**F6 · C text.** The two tests `u == SIZE_MAX` can't be true, and `z->limbs != NULL` repeats a test inside a1_reserve. The test `z->count != 0` is needed. No fault found. The final `return` can't be false after a successful reserve.

## The statements, one by one

| Statement | Exact form | Result |
|---|---|---|
| Width | bits(0)=1; for x>0 the a with 2^(a-1) ≤ x < 2^a | Right. The pair 0, 1 shares width 1, and the author says so. |
| Uniqueness | WidthSpec x a and WidthSpec x b give a=b | Proof right for x>0 (a<b gives 2^a ≤ 2^(b-1) ≤ x). Zero is a separate clause and is fine. Checked for x<2^14 and 18 edges against all a<100. |
| Existence | some a for every x | Right, from repeated division. Same check. |
| Invoice | w=1+u, c=u, u=bits(a) | Exact for the proposed rate, c is the width of the result. The rate itself: F1. |
| Quote bound | u ≤ H, w ≤ H+1, H = digits of the metadata field | Right. |
| Digit equation | the staged digits after h steps are a mod 2^h | Right. Tested for a = 1..2^20 and around every power of two to 2^64-1. |
| Lowest index | x=2^(i+1)q+2^i gives x XOR (x-1) = 2^(i+1)-1, so i = width-1 | Right. 65,606 values. Breaks first at x=0 (F5). |
| Singleton, clearing | x AND (x XOR (x-1)) = 2^i; x AND (x-1) = x-2^i | Right. Same values. |
| XorLowWidth | digitwise XOR gives WidthSpec(x XOR (x-1), i+1) | True as stated. Its premise 0<x follows from LeastOne. |
| Costs of the four arms | sums B, X, Singleton, Direct; 4i+2, 4, 5, 1 primitives | Right for all 255 masks, all four fields. 127 / 128 / 0 confirmed. |
| Walk sums | L = 2+Σ(19+bits(i)), 5k; M as given; 10k+2 and 19k+4 events | Right for 256 masks and 32 density rows. L runs on the evaluator. |
| Density | the mask walk is never cheaper on either axis | Right for the named walk. Scope: F2. |
| Thresholds | mask against tuple a<k+1; against list a<5k | Right. The first holds exactly when k=a. Checked for x<4096. |

BITWISE, SHIFT and index-low have no row in edition 3. Their prices were checked against the pages and by our own machine, not by a run.

## Where the runtime relies on a width

| Place | What it assumes | Justified? |
|---|---|---|
| r.m1_nat.c:84-91 m1_nat_width | count ≥ 1; top limb not 0 unless the value is 0 | Not checked here. By code for parse, copy, predecessor, nat_add, nat_sub_floor (they trim or can't make a zero top). |
| r.a1_runtime.c:462 (E3), 465, 256; r.m1_admission.c:143 | the stored width comes from m1_nat_width of the copied digits | By code. |
| r.a1_runtime.c:343-349 read_natural | the binary text has a high digit 1 | **Only by the intake** in another file, `compiler/m2/integration/child.c:433-440`. read_natural does not trim. A different intake would have to repeat that check. |
| r.a1_runtime.c:1277-1279 sum, difference | the width is measured again from the filled digits | By code. |
| r.a1_runtime.c:1387-1398 length | width = bits(arity), not measured again | By code: the fill writes the same arity. |
| r.a1_runtime.c:457, 598, 1341; r.a1_order.h:90 | 1 for a tuple or a case | By code. No other line writes the field. |
| r.a1_nat.c:7-28 a1_price; r.a1_order.h:40-46 | a, b ≥ 1 and small enough | Zero and the upper bound are tested. That a, b are true widths is trusted. |
| r.a1_nat.c:49-68 size pass | a ≤ 32·count; digit a-1 is 1 (then a sum has m or m+1 digits) | Trusted. No bound is tested before `limbs[i/32]`. Holds since width comes from count. |
| r.a1_nat.c:42-47 nat_compare | no zero top limb, else equal numbers differ | Trusted. Names and hits depend on it (r.a1_runtime.c:165-168). |
| r.a1_nat.c:78-91 nat_add; :92-114 nat_sub_floor | the place is large enough for the measured width | Tested: returns false otherwise. |
| r.a1_runtime.c:1368-1371 get | the index fits a machine word | Tested by width ≤ bits(arity) before the digits are joined. |
| r.a1_order.h:77-86 compare | unequal widths decide; equal widths allow digit m-1 | Trusted, same premise. |
| r.live.c | uses no width | It counts owners only. |

What happens without the premise: 5 stored with a zero limb on top gets width 33, does not equal 5, and nat_add refuses it (`build_c.out`). We found no path in edition 3 that makes such a number.

## Lean text

- Proved: `header_sound` (the premise returned unchanged, since widthFromHeader is the identity) and `invoice_sound` (three parts of its own premise). Neither says anything about bits, a price row or the C text.
- Only stated, as definitions of propositions with no theorem: `WidthUnique`, `WidthTotal`, `InvoiceSound`, `XorSpec`, `LeastOne`, `XorLowWidth`. `InvoiceSound` would follow from `invoice_sound`, but no line says so.
- By reading we see nothing that would fail to elaborate. It uses core only, no `sorry`, no axiom. Lean is not on this machine: NOT RUN.

## Against edition 3

- `length` of a natural already means none at (a+1, 0). The author rightly takes a new form.
- The form ["width", ..] in an edition 3 document is a document error, exit 2, no record (`small.out`). It is not a missing-operation-row report: E3-d has that report only for analysis and rule selection. The author's report needs a new grammar, as WIDTH.md says.
- Width can be computed today by doubling. Its price without entry is (24351, 2597) at 2^63 and (50520, 5600) at 2^96. This is the best argument for the row, and the author does not give it. SOURCE: evaluator, 18 values.

## What was run

| Check | Runs | Differences |
|---|---:|---:|
| Evaluator, linked-exact, both sides from our own machine (`run_ref.out`) | 5,178 | 0 |
| of these: add, sub, compare on 18 × 18 edges, each exact, W short, C short, both short | 3,888 | 0 |
| of these: endings of these three: return 972, work 1,944, construction 972 | | |
| of these: list walks 288, table walks 256, walk steps 256, width loops 18 | 818 | 0 |
| Author's LOW, WALKS, DENSITY, CASES against our machine (`model_check.out`) | 255 + 256 + 32 + 244 | 0 |
| C helper with gcc, address and undefined-behaviour checks; also clang warnings (`build_c.out`) | 2,098,847 checks | 0 |
| a1_nat.c and m1_nat.c, all pairs below 300 and 27 × 27 edges | 907,290 checks | 0 |
| Input digests of the author against the base commit | 10 of 12 equal | PROGRAM-INPUT.md has changed since; 0273's REPORT.md is not in this checkout |

The edges are 0, 1, 2, 3, 4 and 2^k-1, 2^k at k = 31, 32, 63, 64, 95, 96, and 2^32+1.

Planted faults, all seen to fail:
- Evaluator: price +1 (552 of 704 sampled runs differ; the others are construction cuts and starts that end on a read, where the change can't show), wrong result (245 of 704; cuts carry no result) (`plants_ref.out`).
- Rows: +1 on each of the seven price functions (`plants_model.out`).
- C: six faults in the helper, and the four faults that a1_nat.c carries for this purpose: lost carry, lost borrow, no floor, wrong price (`build_c.out`).

Our expectations (`EXPECTED.md`): the clash in F1 and the exception at zero came as expected. The faults we expected in the C text, the Lean text and the walk constants were not there.

## KEEP

`KEEP.jsonl` has 24 starts of edition 3, each run under both observers (`keep.out`). They are ours: the author delivered no edition 3 document.
Why keep them: the 200 files in the edition's four start folders never read or build a natural wider than 8 digits (`frozen_widths.out`), so none crosses a 32-bit limb.
Two starts count as duplicates when they agree in row, order of the two widths, limb edges crossed, and ending.
Wide sums and differences also occur in the older edition under `compiler/m2/frozen/A1`, and some wide compares in `compiler/m2/development/a1_order.json`. If those count, the four compares can go. The strongest are the two `get-index` starts, the borrow through zero limbs, and the construction cuts.

## NOT RUN

- Lean. The author's scripts. The compiled runtime on these starts (live.c needs Windows): the KEEP starts should be run there.
- Interruptions in the 244 variants were compared by rule only, not on the evaluator, since the operation is not in edition 3.
- On a work cut of a sum or difference with two possible widths, our evaluator run did not compare the width set S in the record. The bounds lo and hi of a1_price were checked in C to hold for every pair above.
- The claim that an average set has two members, and all of 0273: not reviewed.
