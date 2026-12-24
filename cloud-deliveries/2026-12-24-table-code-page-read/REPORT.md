# The table, the code and the page, read

- **A, program 14: RETURN as delivered; as mended here it can go in.** The theorems are right. But the folder's own check refuses the piece, four emptied definitions went unnoticed, and the general file couldn't be used for a program of one's own.
- **B, program 13 on edition 4: PASS WITH NITS.** A yes means the least distance, on any input. It came without a check; it has one now.
- **C, the page: PASS WITH NITS, mended.** Two readers came to its end, and each proved another program. Its check missed every way in which I let the page grow old; now it notices all ten.

**What can go in now, on the base of the task:** [table/](table) (four patches), then [page/](page) (one). The order between the two doesn't matter.
**What waits for the freeze of edition 4:** [code-e4/](code-e4) (three patches), on the base with the eight patches of edition 4.

**Still open**
1. **A reader for my own lines**, above all `Table/General.lean`, `Table/Copy.lean`, the end of `Table/Typed.lean`, the new part of `Audit.lean`, and the page of C, which I changed once more after the second reader.
2. **Owner:** the page of program 14 gets a new paragraph and a new sentence, and the start pages get a new page. The old sentence "It isn't checked by machine" becomes false with A.
3. **B and 0585.** `dot/0585` makes a folder of the same name, `reference/lean/E4-shelf`. Three files are the same, byte for byte. Whoever installs both must join the two; I have only looked at the report of 0585.
4. NOT RUN: Windows and macOS; `elan` (I used the Lean 4.34.0 archive); today's `main`, if it has moved from `8ba9ad83`.

Written 2026-12-24T11:58:13Z. SOURCE, run here, unless marked.

## 1. Expected and proved

[01-expected.md](01-expected.md) was pushed before I opened a proof; [02-compared.md](02-compared.md) compares. For B nothing is missing. For A two things were: what happens outside the table, and theorems for other programs than 14.

## 2. Can a definition be emptied unseen?

Four changes each, with proofs that Lean builds.

| | Before | Now |
|---|---|---|
| A: the input forgets changes and places; no tree is a table; "what it returns" is the program itself; the price is "whatever it costs" | 4 of 4 unnoticed by the audit ([log](logs/table-emptied.txt)) | all noticed |
| B: any number is a least distance; every value is a question about one code; the input for edition 4 is made from the answer of edition 3; the price is that of another expression | no check at all | all noticed ([log](logs/code-faults.txt)) |

- For "before" I refreshed A's digests and let its warnings through. A pinned the SHA-256 of its files, and that noticed every change, a new comment too. So its eight faults never reached the audit. I took the digests out.
- With `whole_outside` the first change of A can't be carried through any more: that theorem would be false.

## 3. Program 14 for somebody who copies it

- **Does the page say what a lookup outside the table gives?** Only half: a way of a wrong length ends in a failure. It didn't say that a table for n = 5 has 16 places, and that place 7 gives 0 without a failure. It does now.
- **The author is right about wrong shapes.** Run here ([log](logs/shapes.txt)): a fork of five is read, and the next store drops the fifth field; a fork of one gets none in three places.
- **What one may rely on, proved for any program with the two definitions,** under any names and with any values: after a store, a lookup there gives the value, and everywhere else what it gave before; a way of another length gives nothing; and both prices. Only for tables made with `zeros` and `change`, or checked.
- **Was the general file good for that? No.** One theorem was about trees in Lean, the other about prices in program 14. The new one asks for two facts, each shown by `rfl`. The audit tries it on a copy with other names and places.

## 4. Does edition 4 help program 13?

- **The numbers are honest, the use is small:** −1.2 % and −1.0 % work on the shelf's two inputs, −3.4 % at most in my runs. The proposed sentence gives only the largest example, where it is −2.6 %. The README now has the small ones first, and says that the program gains little.
- **A row as one number: yes, and it is short.** [rows/](rows) has the program: 13 definitions, 230 sites, and no certificate at all.

| | Edition 3 | One definition changed | Rows as numbers |
|---|---|---|---|
| shelf, input 1 | 4,115 | 4,067 (−1.2 %) | 1,850 (−55 %) |
| 16 places, 6 rows, d = 1 | 244,106 | 235,914 (−3.4 %) | 68,847 (−72 %) |
| 32 places, 6 rows, d = 9 | 498,303 | 481,407 (−3.4 %) | 354,394 (−29 %) |
| 64 places, 4 rows, d = 27 | 316,469 | 307,765 (−2.8 %) | 459,262 (**+45 %**) |

- It loses where d is large, since it counts the ones of a word one by one. Its answers agree with counting on 644 questions. What a proof would need is in [rows/README.md](rows/README.md): one new step on numbers, four inductions, the rest is there.

## 5. The build

- From nothing, one thread, with other work beside it: A in 6 min 29 s, 2,082 theorems, 58 files read again by `leanchecker`; B in 3 min 35 s, 752 theorems, 12 files; both only on propext, Classical.choice, Quot.sound ([log](logs/fresh.txt)). C from nothing with its three files read again: [log](logs/page-fresh.txt).
- Faults: A 47 of 47, the 38 old ones among them ([log](logs/table-faults.txt)); B 9 of 9; C 10 of 10 ([log](logs/page-faults.txt)).
- Each patch builds without a warning; those after the first with kept modules. The patches give the trees that I tested ([log](logs/apply.txt)). After table and page `reference/lean` is `6e9ecc3698a2a107e27bf25907481c542765b46f`.
- A as delivered: 39 warnings, so the check says no ([log](logs/table-as-delivered.txt)). `git apply --index` refuses the delivered patches of A and C; `patch -p1` takes them.

## 6. The page

- **First reader, page as delivered:** came to the end and proved a multiplication with two definitions. Stuck at "with the E3-shelf proof files installed", at where `Runs` and `value_of_run` stand, and at 18 words that nobody explains.
- **Second reader, mended page:** came to the end and proved that a program halves its input. None of the hints was wrong. Its remarks are in the page now. I compiled both proofs again. Both readers were subagents, no people.
- **Mended:** the file you run is the file you prove; one command makes a program ready, also one of your own; what is printed stands in the page; a section on your own program. About three screens.
- **What the theorem doesn't cover** has a section of its own: compiled programs, the evaluator, a machine that runs out of memory, runs that don't return.
- **The check:** as delivered it passed with another price, another statement, two names that don't exist and a dead link in the page ([log](logs/page-faults-before.txt)). It can't check the sentences.

Subagents: the two readers. All else, and all judgments, are mine.

Lessons: a digest over a proof file hides whether the audit works; take it away before you count a fault as noticed. And a fault run counts only if the unchanged piece passes the same run: one of mine didn't.
New ideas: PROPOSED · each fault with "all proofs mended" in its title should have to build, as the check of B now asks (reference/lean/E3-shelf/checks) · program 13 without a certificate could prove what a no means (rows/) · one number for each place, with a bit for each word, would treat all words at once (edition 4's examples).
