# The page of the next edition, and the design against edition 3

**No slip of edition 3's page was found.** Its freeze needs no change of the page. One question is due before it, see 1 below.

| Delivery | Verdict | Why |
|---|---|---|
| dot/0430, the page of the seven operations | **PASS WITH NITS** | Every table is right. The prose needs [page/PAGE.patch](page/PAGE.patch) before anybody builds from it |
| dot/0431, the design against edition 3 | **PASS WITH NITS**, but its `DESIGN.patch`: **RETURN** | A good map. `git apply` puts the patch at the end of DESIGN.md without an error. [design/DESIGN.patch](design/DESIGN.patch) replaces it |
| dot/0432, the loop | **PASS WITH NITS** | The definition holds. The owner's page is replaced by [loop/OWNER.md](loop/OWNER.md). The whole can wait |

## Still open

**For the owner**

1. **Before edition 3 is frozen: `else`.** DESIGN.md (line 2037) promises that this question comes back to you before design or implementation closes. A case over `truth` with an `else` gets the number 0. Edition 3 gives none and doesn't run the `else`. Lean: freeze it so, for this edition's two profiles only.
2. **The next edition.** DESIGN.md (line 2007) says, decided, that the limit on what is alive at one time comes in the edition after edition 3. Now the seven operations are the next edition. Lean: the seven first, then the limit.
3. **The page of the seven:** the price of `and`, `or`, `xor`; the order of names in a division; a division without room for its buffer; the 8,000,000 digits. Leans and the cost of a no are in [page/OWNER.md](page/OWNER.md), "yes to all" is possible.
4. **The loop:** wait until 2 is done? Lean: yes.

**For the project**

- DECISIONS.md has no row for the decisions on the seven operations. Ready sentences are in [design/PATCH.md](design/PATCH.md).
- The descriptor of a4-pair doesn't exist. The page now says so.
- The corrected page was read once by a fresh reader. The five small corrections made after that have had no reader.

Statements here are INFERENCE from my own reading and runs unless marked. "The evaluator" is main at `93fdc265` with the four patches of `seven-in-todays-evaluator`, built with OCaml 4.14.1.

## 1. The page, sentence by sentence

Details: [page/SENTENCES.md](page/SENTENCES.md).

- **Called decided, and it isn't:** that the bitwise operations are built first, and that nothing is kept of a dead value.
- **Missing:** the decision on the remainder, and two of the four open points.
- **False:** three sentences. The worst calls the labels K0 and H0 placeholders. Any other label is refused.
- **Two readings:** the ten sentences that I tested by their nouns, and two more. Example: "schedule" means the steps of a price and also the planned stop of a run.
- **Tables:** 86,564 checks over all numbers below 128 find nothing wrong. They cover the sets of widths, the reserved room and the steps of a division.

## 2. Twelve starts from the page alone

I froze the records before I opened an evaluator. **22 of 24 were equal at once, byte for byte.** The other two belong to a start of mine that broke a rule of edition 3. Repaired, it agrees too. The same page-only program then gave 1,400 more equal records on the starts of others, after I put one misreading right. Seven planted faults were all noticed.

I hesitated in seven places ([page/twelve/HESITATIONS.md](page/twelve/HESITATIONS.md)). One misled me: whether the digits of a number are a text or a list.

## 3. The design against edition 3

Details: [design/ROWS.md](design/ROWS.md), [design/QUESTIONS.md](design/QUESTIONS.md). Subagents did this reading and the loop's; I checked their main findings against the texts.

- **40 rows, chosen by a rule fixed beforehand:** 33 right, 7 in the wrong class. Six of these say NARROWER where the design speaks of something that edition 3 doesn't have.
- **How far to trust the rest:** as a map, yes. LATER had 0 errors in 14 and SAME 0 in 7. NARROWER had 6 in 12, so its count of 129 shouldn't be quoted. Some rows cover over 100 lines, where one differing sentence can hide.
- **The 11 contrasts:** no slip of the page and none of the design. One is a narrowing on purpose, one is the open question on `else`. The other nine are no difference in a rule.
- **The 14 questions:** only number 4 (`else`) needs the owner. Number 11 misses the clash in point 2 above.
- **Missed by the table:** "bare none" means a paid result in the design and an unpaid one in edition 3.

**The patch** changes four lines, each with its row in DECISIONS.md:

| Place | Change | Row |
|---|---|---|
| §8.8 | the form of a document is checked first | 876, 878 |
| §10.9 | a compiled program reports how many values it still holds | 874, 875 |
| §19.3 | the provisional limit on depth | 879 |
| list of open questions | the C compiler is no longer open; its settings are | 877 |

It applies on `93fdc265` and moves no line number. I dropped the contributor's paragraph on the output counts of G2, which is a rule for reading one test result.

## 4. The loop

Details: [loop/REVIEW.md](loop/REVIEW.md).

- **The six questions:** two are the owner's, three are technical, one is already decided (a start value is always given). Three were missing: now or later, a row at all or not, and the price of a round.
- **The leans** are good. One cost was not named: a row gets a lower number than its own parts.
- **Why it can wait:** a repeat for one value works today as a call to itself in last place, at about 54 units of work a round instead of 2. Only the row is new, and its rules depend on the limit on living values.
- **Checked:** the contributor's 2,909 documents again, and 3,000 other loops against a second small model, without a difference. A planted fault gave 996.

## NOT RUN

- Any compiled program; the Windows toolchain; `compiler/check_pins.py`.
- An evaluator with a loop. There is none.
- The other 287 rows one by one, and the owner's records behind DECISIONS.md, which aren't public.
- Two starts of the author's set at the build's limit (4 runs) and five with `length` or `get` (10 runs), against my page-only program.
- A second reader for the new page on the loop.

Lessons: a patch without context lines can be accepted by `git apply` and still land in the wrong place. Apply it to a copy and look where the lines went, before judging its words (`design/PATCH.md`).
New ideas: (1) keep `page/twelve/derive.py` as a test of the page: after each change of wording somebody mends it from the text alone (pages); (2) let a script refuse the word DECIDED on a page when no row of DECISIONS.md is named beside it (pages, design); (3) before each freeze, search DESIGN.md for "before … closes" and "returns to the project owner" (freezes).
