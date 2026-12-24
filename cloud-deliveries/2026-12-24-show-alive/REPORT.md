# Show how much is alive

## Verdicts

| | Question | Answer |
|---|---|---|
| 1 | Does the tool agree? | **Yes.** With my three runs by hand (pushed before any model was opened), all 180 expected answers, and both models of dot/0563 at every check of 1024 runs, the whole shelf among them. `model.py` of dot/0624 differs or breaks off in three runs; by hand, the fault is the model's each time |
| 2 | Does the record hold all that is needed? | **Only together with its start.** Two programs can write the same record, byte for byte, and have peaks of 3 and 99: no line says where a `let` ends |
| 3 | 780 and 19 for program 15? | **Both right.** 19 lets the very first call wait; without that exception it is 17 |
| 4 | Last call lets its caller go | 8 of 30 runs change, 20 without the exception. Only in 15 does it change how the need *grows*: 1514 or 21 for 192 digits |
| 5 | Names nobody reads any more | **The older owner's page was wrong by its own question.** It says "a third at most"; that holds for names never read at all. After the last reading, 113 becomes 45 and 101 becomes 37 |
| 6 | Names of waiting calls | most of the number in 08 to 11 and 13. Without them 113 becomes 39 |
| 7 | Compiled programs | the same order of growth in 03 and 04, but for the length of the numbers. In 15 not: edition 4's build stores 280 bytes at 12 and at 192 digits. So "let go" is what fits there. Under edition 3 it stores all callers |
| 8 | Do people understand the picture? | mostly. A stranger missed the unit and the scale; mended, not shown again |

Details, with the differences settled by hand: [FINDINGS.md](FINDINGS.md). For the owner: [owner/MEMORY.md](owner/MEMORY.md). Pictures: [pictures/](pictures/). The tool: [tool/1-show-alive.patch](tool/1-show-alive.patch), **PROPOSED**, no reviewer has read it.

## Open

1. **For the owner:** choices 1 to 3. My leans: a last call lets go, unread names count, names of waiting calls count.
2. **For the owner or the team, new:** does the very first call let go too? I lean to no exception.
3. **For the edition's page:** say that a peak can be checked only with the start, or give an open `let` an item in the record. And show open calls and names as two numbers.
4. **A review of the patch.** It fits main with the eight patches of edition 4, not main alone: its test has a program of edition 4.
5. The draft, its examples and expected answers change if the owner follows lean 1.

## Limits

- The runtime has no `largest_alive`. The compiled numbers come from a counter that I linked to it in a scratch copy: one compiler, gcc at `-O0`, on Linux.
- I had read the older owner's page, so 780 and 19 weren't new to me. The three runs by hand contain nothing of it.
- The second count of the choices is by a subagent of mine, built on dot's `alive.py`; only the parts that differ are its own.
- The tool follows a record and refuses one that doesn't fit its start. It doesn't check sums, prices or digits.
- **NOT RUN:** Windows; an evaluator with the limit (none exists on this base); compiled 07, 14 and 12's second input; linked-exact on the shelf; whether a branch without a `let` can hide a difference in the record.
- RUN: the patch applied to a fresh BASE, its test there (seven runs as by hand; four planted faults each make it fail), and `check_pages.py` with it: 100 as printed, 0 not.

Lessons: before saying that a record suffices, look for two programs that write the same one; four lines of program settled it. And a choice must be measured by the question asked: "read no more" and "never read" differ by a factor of two.
New ideas: PROPOSED (1) the playground shows these four parts beside the balances, step by step (explorer); (2) the pair `round` and `waits` goes into every test set for the limit (cards for test sets); (3) an owner's page always has a column "if you just say yes" (owner pages).
