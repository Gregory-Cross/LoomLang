# The text theorem for edition 4: read, mended in one place, and rules

**1. Edition 4's version holds, with one change.** One of the 26 suppositions was false of the real runtime: `r_hand` said that after a hand-over the array `pass` holds the new arguments and nothing else. In 171 of 615 real hand-overs an old cell lies behind them. Nobody reads it, and the proof doesn't need it: the sentence now speaks of the filled places only, and everything is proved again. The other sentences I was asked about hold ([02](02-reading.md)).

**2. "Or the runtime notices" hides no case that nobody notices.** Each such way out leads to exit 2 or 3. The risk is in the other half: 75 of 352 runs in which I let a function give *true* with a wrong state ended with exit 0 and another record. That half is supposed ([02](02-reading.md)).

**3. The public sentence promised too much in one more place:** the seven operations' arithmetic isn't proved about the runtime, it stands inside one supposition.

**4. How a user recognizes a run is now in the theorem:** the last line has `"kind":"public-projection"`; a report is one single line with `"kind":"pre-entry"`. Three suppositions by name, the rest proved ([03](03-begins.md)).

**5. The digest is compared, and the fifth wrong text falls** ([03](03-begins.md)).

**6. Rules are proved whole,** not only begun, with one supposition more ([04](04-rules.md)). Accepted, digest included: **13 of the shelf's 15 programs** (the other two have no text) and 437 texts of edition 4's own set, all that have a run but one.

**The sentence for edition 4, as it may stand once somebody else has read rules, begin and digest:**

> For Loom programs that the language admits, made of any number of definitions that call each other and themselves, each with one body or with rules of which one fits every call, of literals, `let`, addition, subtraction, comparison, the seven operations on digits, products, quotients and shifts, tuples, cases and choices: if a small checking program, whose yes is proved in Lean to be enough, accepts a C text for a start document with such a program, and that text is run on any start, with any allowance and any planned interruption, and ends with exit 0 and a last line of the kind `public-projection`, then its record has exactly the payments, the balances and the end that the language prescribes. (The other answer with exit 0 is a report, a single line of the kind `pre-entry`.) This supposes, by name, 30 things about the C compiler and the runtime library that were tried and aren't proved; among them that each single payment, with its price and its arithmetic, is right. Not proved either: that the checking program reads the document rightly.

**What may be said today,** resting on what two have read: the same without the rules, "is run on a start of this program that the language admits, ... and the run begins" in place of the last line, with 26 things, and with "not proved: that the text carries this program's digest". The words on payment and arithmetic belong in it too.

## Still open

1. **Nobody but me has read** the rules (`Rules.lean`, `r_match`, `Doing` and `placesOf` in `Source.lean`), the changed `r_hand` and `c_enter`, and `Begins.lean` and `Digest.lean`. The last two were written by a subagent and read by me.
2. **The way from the JSON to the program** is compiled Lean, not proved. It is the largest gap left on this side.
3. **How a line's bytes say an event, and the arithmetic of `a4_nat.c`**, are supposed in `r_step`.
4. A definition by rules that may match nothing has no text, so nothing is said of it.
5. NOT RUN: Windows, the pinned compiler, development mode, -O2 for the runtime's own files, storage that fails inside `a1_match`, clang for the starts of [begins/](begins).

Written 2026-12-25T00:25:30Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## In numbers

- **From nothing**, from the delivered patch: no warning, 1,073 theorems on Lean's three axioms at most, `leanchecker` over all 20 files, 18 texts through the kernel ([05](05-build.md)).
- **Planted faults:** edition 3, the 35 not repeated before: 35 of 35. Edition 4: 43 of 43, two of them only when run alone, for want of memory. Begin and digest: 19 of 19.
- **Real runtime:** hand-over 4,017 runs, rules 8,517 runs and 11,429 searches, begin 2,400 and 758 starts: no difference. All planted faults seen, one only after I had added inputs ([trial/RESULT.md](trial/RESULT.md)).

| Task | File |
|---|---|
| 1 | [01-blind.md](01-blind.md), pushed before I opened a Lean file. Not wholly blind: I had read the last report |
| 2, 3, 4 | [02-reading.md](02-reading.md), [trial/](trial) |
| 5, 6 | [03-begins.md](03-begins.md), [begins/](begins) |
| 7 | [05-build.md](05-build.md), [runs/](runs) |
| 8 | [04-rules.md](04-rules.md); the statement was pushed first, [rules/](rules) |
| Lean | [e4/E4-text.patch](e4/E4-text.patch) adds the whole folder `reference/lean/E4-text` to main 9100b7f1 with patches 1 to 12; [e4/lean](e4/lean) is the same without its texts, [e4/changes.diff](e4/changes.diff) what differs from text-theorem-five |

Lessons: an example machine shows that suppositions don't contradict each other, not that they are true; `r_hand` was satisfiable, false, and passed 2.5 million checks, because it says "equal" of a whole array where only its first places are used. For each "=" in a supposition ask what lies beyond the part that is read (02-reading.md).
New ideas: PROPOSED · state suppositions about arrays only for places that are read, and look through the others for the same "=" (reference/lean/E4-text) · have `a1_receive` empty the driver's cell in development mode, so that a late reader is noticed (compiler/m2/runtime) · run the address sanitizer once over the set's images, since a write past an array is the one fault that the runtime can't notice (compiler/m2/development) · in `check.py`, let compiled Lean refuse a wrong text first and the kernel only the right ones, as a refusal can cost it more than 14 GB (reference/lean/*/checks) · next step after this: prove the reader from JSON to `Written`
