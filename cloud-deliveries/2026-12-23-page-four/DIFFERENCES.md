# The page against the draft: every difference

For a reviewer with an hour. The draft is dot/0430's page with `page/PAGE.patch` of `claude/cloud-2026-12-23-page-and-design`; READING.md has its digests. Numbers such as A7 are those of READING.md, R means a doubt of a blind reader (FINDINGS.md, part 4).

**Where to spend the hour.** (1) The parts marked **rule**: they say something that the draft didn't say. (2) The table "How E3 is read" in E4-a. (3) "What the reader takes" in E4-a. All else is wording, and `checks/check.py` holds the tables against the draft and the evaluator.

## Why no whole page

**Decision: the page stands on edition 3's page and doesn't repeat it.** PROPOSED. Reasons:
- Edition 3's page is frozen and bound here by its digest. It can't move under this one.
- A copy would put 70,000 bytes before a reviewer in which nothing may differ, and two places for each rule for ever.
- A reader wants one place for what he needs, and most of it was already whole: MEMBERS has every member of every line, also the old ones. The reader's rules, the names and the interruptions now stand here in full. From edition 3 come the old prices, the grounds, calls and rules.
- Three blind readers worked so and made no mistake in 28 answers. Their complaint was edition 3's long paragraphs, which a copy would keep.

So nothing of edition 3 is copied. The page quotes 14 passages of it, each quote stands there exactly once (`checks/check.py`), and no sentence of 60 letters or more is in both. Not everything is new, though: "What the reader takes" says some rules of E3-a and of the input page in other words. That is the place where a slip could hide.

## EDITION.md

| Place | Difference | Reason |
|---|---|---|
| Head | Standing in two paragraphs. The three open answers stand together, marked (Q1) to (Q3) in the text. DECIDED, SOURCE and PROPOSED are gone from single paragraphs | With the freeze all is decided. `owner/OWNER.patch` then takes two paragraphs and the marks away, and no sentence of a rule changes |
| Head | "Words" as a list; standing zero, admitted none, bare none, wrong kind, document error, ground, build are new | B1 to B14, R |
| E4-a | The list of the owner's decisions is gone | It repeated rules that stand elsewhere on the page. For the remainder of integers there is no rule here, since the edition has no integers. The decisions belong in DECISIONS.md |
| E4-a | Table of the files with digests, and which one holds before the others | C1 to C7, D1, D2 |
| E4-a | The list of eight changes became a table that quotes edition 3's words | A4 to A6. **New in it**, and all follow from the old list: the binary operations wait for both operands; all nine sized rows measure after the hold; which rows form a value; n counts values; the storage sentence of E3-b |
| E4-a | "What the reader takes" | **rule**, for the name `entry` and for white space. The rest is E3-a, the input page and its old lines in one place (K2 to K4, C7, C9) |
| E4-b | "What an operation gives": without its column of sources. One sentence that a wrong kind wins over a divisor 0 | the sources are in E4-h. Tried on the evaluator |
| E4-b | Prices: the letters u, l, B, K, L before the table; seven names in place of "`mul.wrong-kind` and six more". Every number as before | A9, A10 |
| E4-b | "Why the price is so" is marked INFERENCE. "at most R digits written" in place of "R" | c ≤ R digits are written |
| E4-b | Table of phases: the far shift has its row, the refusals a column for each axis | A1, A2 |
| E4-b | `deficits` and `requested`: one point each for all kinds of rows | A14, A24 |
| E4-b | S: the text before the table. The zero mark isn't used, no other fragment shows S. The table is the same but for u and l | A11, R |
| E4-b | Certified stop: its phases, what `minus` becomes | A13, R |
| E4-b | Digits read: what "range" means comes first; the bitwise rows name both operands; the order is that of the table | A7, A8 |
| E4-c | Names as a table; what "uses" means | A15, A16, R. **rule** in this: a literal in a definition that nobody calls is a use, a pattern isn't. The evaluator does so; the draft left it open |
| E4-c | Which events form values, and which don't | same rules, sorted |
| E4-d | What a live site is | **rule**, from the input page, the section on checks before entry. Edition 3's page uses the word without saying it, and its contract refers to lines of a program. R. Tried on the evaluator |
| E4-e | "after" and "cause", document errors of a schedule in one sentence | A20 |
| E4-e | Exit 0 for every run with a projection | E3-e says it. R |
| E4-e | Limits of a build: *incomplete* is defined; exit neither 0 nor 2; the limit comes before a stop at `commit` | **rule**, both. Exit 2 means a refused document, so it must not be one. The evaluator has 4, an image 3 |
| E4-e | The limit of 8,000,000 digits isn't mentioned any more | It is one evaluator's own (A29, D7) |
| E4-e | No room for the buffer: "incomplete", with the words of the paragraph above it | same rule |
| E4-f | "FREEZE.md names the frozen starts" | the draft said "outside this page" |
| E4-e | The buffer of a division can come before a refusal for construction and a stop at `hold` | R. It follows from the time at which an image asks |
| E4-g | The conditions for the freeze moved to FREEZE.md; which program a build refuses that lacks a row | they are no rule of the edition. D5 |
| E4-h | "Nothing has to be looked up here" | C6. The six pages hold for a4-pair in nothing |
| E4-i | Example: one start, its division, the fragments of one certified stop | R, and page-and-design had asked for one. Made by the evaluator |

## MEMBERS.md

No member was added or taken away, and no value changed. `checks/members.py` compares all tables with the draft.

| Place | Difference | Reason |
|---|---|---|
| Head | Belongs to E4 and stands in place of E3-h; what an empty "When" means; x, y, a, b, i, j | D2, C10 |
| Lines in order | which analyses are cut | the draft's half sentence was hard to read |
| `requested`, `deficits`, `phase` of an event | say what a refusal for construction and a stop at `hold` give | A24 |
| `gamma`, `route`, `contributions`, `affordable` | the empty cell has its value | nothing was said |
| `digit_ranges` of `order_witness` | two ranges | A26 |
| `primitive`, `position_check` | when they are there | A25 |
| `expected`, `observed` | [choice, count, alternative] | R |
| `argument_paid_event` | for a bare none | R |
| "none" as a result | "the admitted none" | R |
| "How some objects are nested" | taken out | It repeated the tables, with members in another order than the record and names without quotes |

## DIVISION-PRICE.md

The schedule, the theorem and its proof are the draft's, word for word but for labels.

| Place | Difference | Reason |
|---|---|---|
| Head | its place in E4 | it spoke of what it replaces on DIVMOD.md |
| Section 1 | the ranges in one sentence; why R+T is a+b+5+8p | A27 |
| Sections 3 and 4 | taken out: comparison with older prices, bounds on w/N, answers to a review, five starts at old and new prices | They add no rule. They stay on dot/0430's branch |
| "What is not claimed" | shorter | the same points |

## New

`descriptor.json`: 41 rows as data, on the base of edition 3's descriptor. Prices, sets and ranges are written so that a program can evaluate them, and `checks/check.py` does. It isn't the place holder of the compiled side, which has only prices.
