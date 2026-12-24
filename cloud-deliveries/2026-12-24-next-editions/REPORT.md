# The next two editions: two drafts read

## Verdicts

| | Ready to be decided on? | What has to be mended first |
|---|---|---|
| **A. Limit on what is alive** (dot/0633) | **Yes, for the owner's choices. No, for writing the evaluator.** The counting is sound | one row contradicts edition 4 (0 shifted left), two baselines are named, five points of the record are missing. And the owner must see one consequence that the draft doesn't show: a call in last place of another definition keeps its caller, which makes 780 of 19 for program 15 |
| **B. Integers** (dot/0632) | **Not yet.** The answers are right, the choices aren't laid out | a division of two 100-digit numbers costs 42,498 instead of 885; one kind of number or two is settled in passing; "undefined" for x/0 isn't worked out; the pages are silent on old operations with a negative number |

**Order:** two editions, the limit first ([ORDER.md](ORDER.md)). I decided nothing.

| Point | Result |
|---|---|
| 1 | [BEFORE.md](BEFORE.md), pushed before I opened a branch of dot. All three cases for A have a clear answer in the draft; of the three for B, the four divisions and the zero do, −7 by 0 stands open there too |
| 2 | **The 150 documents are fifteen tests, nearer to twelve.** Four of them notice whatever all notice. 30 new ones, answers pushed before any run: 30 of 30 agree with both models, and with the reference evaluator where the limit doesn't stop the run |
| 3 | Twelve planted changes: the 150 notice 7, the 30 notice 11, together all 12 ([memory/READ.md](memory/READ.md), E). "An unused name keeps its value" is the draft's own rule, so I planted the opposite |
| 4 | A visitor understands the number if its parts are shown. For program 15 I have no good answer except "our rule" |
| 5 | Eleven choices with their cases, and seven programs that divide by 0 ([integers/READ.md](integers/READ.md)) |
| 6 | A reader with only the two pages agrees with my 30 answers in 28. In the other two the pages are silent |
| 7 | Neither needs the other. The peak can be *shown* today without an edition, and signs can come as a small library |
| 8 | [owner/MEMORY.md](owner/MEMORY.md), [owner/INTEGERS.md](owner/INTEGERS.md) |

## Open

1. **For the owner, memory:** does a last call let its caller go (my lean: yes); do unread names count (yes); do names of waiting calls count (yes); is the third lack noted (no); are repeated parts written once (yes).
2. **For the owner, integers:** one kind of number or two (one); x/0 ((0, x)); does the sign cost (no); how −8 is kept (sign and 8); digit operations for negative numbers (later).
3. **The register** says that the limit comes in the edition after edition 3. Edition 4 comes without it. That needs a line.
4. When older evaluator images are rebuilt (Q4 of dot/0563) is a question of planning; I left it off the owner's page.
5. My lean on the last call changes the draft: its page, its examples and the answer of my R5 would have to be made anew. None of the 150 would change.

## Limits of this work

- I had read the draft and its models before I wrote the 30 answers; they are mine, but not blind. Both models are dot's, so their agreement is no independent proof. The evaluator checks endings and prices, never the live size.
- **NOT RUN:** an evaluator with the limit (there is none), the full text of its record, compiled programs, Windows, integers in any evaluator, a library with signs beyond the sum, the Lean files, dot's own panels.
- What languages other than Python and Rocq do is mostly from memory; the pages of Lean and Isabelle couldn't be reached from here.
- RUN here, Linux, OCaml 4.14.1: the evaluator built from the base with the eight patches (all apply cleanly), my 30 and dot's 150 documents, the 15 shelf programs in the model, 17 planted changes, 13 planted integer faults. `docs30.json` is written by `docs30.py`; each `.txt` is the output of the script beside it.

Lessons: sizes aren't cases. Count a test set by the planted changes that its members tell apart: 150 documents came to 12 patterns, and 30 chosen by missing rule closed five holes.
New ideas: PROPOSED (1) a tool that shows the peak and its four parts beside a record, before any edition limits it (explorer, shelf); (2) each list of expected answers comes with its table "planted change by document" (cards for test sets); (3) every price table of a draft is printed beside the present one at 3, 100 and 1,000 digits, which shows a factor of 48 at once (cards for prices).
