# 8. The way on

All PROPOSED. Times are for one Claude session working alone, with its tests. They are guesses from this delivery, not measured.

| Order | What | Why then | Size |
|---|---|---|---|
| 1 | **A second reader** for `textcheck.py`, who writes wrong texts before reading it | nobody but its author's side has looked at it | one session |
| 2 | **Tests for the runtime facts that no test covers** (RUNTIME.md, last table) | cheap, and each accept rests on them | one session |
| 3 | **Rules with patterns** | the largest gap: 239 of the 335 texts that are outside have them. A new form in the walk: `match`, the heads' tables, the variables' cells; no `else`, so all paths can jump. `certify.py` shows that it fits | 70 to 100 lines, one session. In Lean: one more kind of `Cont`, and the failure without a match as an end. One session |
| 4 | **Images that only report** (a program with a ground), and an analysis as an operand | 96 texts. No walk is needed, only the list of sites and the report's text | 40 lines |
| 5 | **The printer (K19)** | the weakest step. First as a test: one program with cells numbered in two ways must give one record. Then each member's source as a table that a script compares with `a1_records.c` | one session, then open |
| 6 | **Edition 4** | after its emitter exists and its page is frozen. New operations are new rows and prices for the runtime and one word each for the checker. What costs is a new *carrier* of values or a new way to jump, for example a call of another definition in last place | half a session for operations; one for calls in last place, whose driver functions are a new form of body |
| 7 | **The checker itself in Lean** | when its form has stopped changing. The core is there; missing are the reader of the text, the tables and the digest | several sessions |

**Rules before edition 4.** Rules are in the programs that we compile today, and edition 4 keeps them.

## How to use it

| Where | Worth it? |
|---|---|
| **At each build** | **Yes, as a line that reports first.** It takes about a millisecond for each program. For two weeks it only writes ACCEPT, REFUSE or OUTSIDE into the manifest and stops nothing |
| Then: REFUSE stops the build, OUTSIDE is written down | once the second reader is through and nothing right has been refused |
| **Before a release** | every program of the release must be ACCEPT, or be named as OUTSIDE with its comparison runs |
| **Only in tests** | too little. The tests' programs are the ones that are compared anyway. Its use is for the program that nobody has run |

What it replaces: many starts for each new program with the aim to test the *emitter*. What it doesn't: the starts that test the runtime, `check_image.py`, the comparison with a second evaluator.

**A cost to know.** Each change of the printed form needs a change here. That is its purpose, but it makes a patch of the emitter a patch of two files. Whoever changes the emitter must not be the one who changes the checker.
