# The Lean text of edition 3: last reader, and the next edition begun in it

Written 2026-12-23 18:01 UTC, after everything else here was pushed. Base: main 93fdc265e41a1e910689d3c11165d84f41b45463, still the newest main then.

**Verdict: `ALL.patch` can go in now. No further reader is needed.** SHA-256 9497fdc9c6db6a9559b02cbbe681c45851e65ce7efd323ff369e695b3efd6869.
It is the second reader's four parts and my corrections (`parts/5-third-reader.patch`) in one.

| Part | Verdict |
|---|---|
| 1 · proofs | **PASS**, as two readers said; built and used, not read line by line again |
| 2 · corrections | **PASS** |
| 3 · reader of documents | **PASS**, `byteLines` too |
| 4 · from the run to the body | **PASS**, with words added: it holds without a scheduled interruption |
| dot/0433, seven operations | **Don't build on it.** Right arithmetic, but a second model beside main's |
| my extension of main's text by five operations | author's verdict only: **needs a reader** |

**Still open**
1. **The extension** (`extension/EXTENSION.patch`, on top of `ALL.patch`) has been read by nobody but me.
2. **Owner:** the steps of a bitwise operation, R+1 or 2(m+1). I took R+1. The definition is one line; an example program and the stored answers follow it.
3. **Owner:** whether the next edition is to grow in this folder. The patch does so and marks it PROPOSED.
4. Product and division are not in it. The product fits as the five did; a division forms three values in one event, and three theorems on names count one.

## Parts 1 to 5 ([REVIEW.md](REVIEW.md))

- **The statements** say what their comments say. The two examples on the greatest common divisor say together what a person means. One gap: `runs_iff_body` is false under a schedule, and the words didn't say so.
- **`byteLines`**: 28 files with wrong bytes, CR LF, empty lines, no last line feed, two documents and lines of 8 million bytes: no difference from the evaluator.
- **Build** from nothing with Lean 4.34.0: 1268 theorems, Lean's three axioms at most, no warning.
- **Twelve faults of mine: 6 were noticed before, 12 are now.** The folder's own: 40 of 40.
- **Four sentences** said more than is proved, or too little; put right.
- **My lines that nobody else has read:** those sentences, four comments, five examples in Checks.lean that repeat theorems word for word, `cuts` in compare.py, three faults in faults.py.
- **Why no reader is needed:** no definition, statement, proof or line of the program changed. The new checks can only fail where the old ones passed.

## Part 6 ([DOT-0433.md](DOT-0433.md))

Its "program" is either an old one or a single operation on two given values, so `old_preserved` is true by definition. Its price depends on the work that is left, which two of main's four theorems can't bear.
Its prices are right: they equal mine on 15,800 pairs of operands (`tools/Beside0433.lean`).

## Part 7: the better beginning, made for five operations

`and`, `or`, `xor`, `shl`, `shr` stand in main's own definitions. The page for it is `EXTENSION.md` inside the patch.

- **Proved: a program of edition 3 behaves in the larger language exactly as before.** Same admission, end, balances, events, prices and names, for every schedule, input and allowance. The old definitions are kept as a copy that a script makes from main.
- **The old theorems hold for the larger language.** Of 415 statements 414 are unchanged, and one lists the five new prices too.
- **New:** the construction is the width of the value; the bounds shown at a refusal are right and sharp; a shift that is refused without a price has too little work; a program for ⟨⌊n/2⌋, n mod 2⟩ at an exact price.
- **Compared** with the evaluator that has the operations: 430 of its starts and 1,400 drawn programs, 0 differences. 700 drawn programs of edition 3: 0.
- **Checks:** 1883 theorems on the same three axioms; 48 of 48 planted faults noticed, eight of them new.
- **For its reader, above all:** `Edition3/Same.lean`, `Entry.lean` and `Record.lean` (the maps `up` and the four theorems), the quotes in `Price.lean`, `nstepLazy` in `Names/Run.lean`, and `checks/edition3.py` with its list `CHANGES`.

## NOT RUN

Windows and macOS; a proof checker other than Lean's own; the digit proofs of dot/0433 (Lean 4.8); paid shifts near 8,000,000 digits, for which `e3run` gave no answer within 2 seconds; the draft's price 2(m+1). I used no subagents: each part needed the one before it.

Lessons: a document made by hand can be refused by both sides, and then "0 differences" says nothing; look at one answer of each kind before counting.
New ideas: PROPOSED (1) keep a frozen copy of the old definitions, made by a script, whenever a formal text grows, so that "nothing old has changed" is a theorem; (2) let a price never look at the balance, and prove a stop without a price as a theorem about it; (3) for the division let an event form a list of values, since the names theorems then need one change, not three.
