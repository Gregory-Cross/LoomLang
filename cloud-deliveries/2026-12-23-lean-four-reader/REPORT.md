# Edition 4 in Lean: second reader

Written 2026-12-23 22:34 UTC, after everything else here was pushed. Read: `PLACE.patch` of claude/cloud-2026-12-23-larger-reader, SHA-256 `f35a2c18…3ec19e`, on 1c991f7.

| Part | Verdict |
|---|---|
| **Install it?** | **Yes, with `MEND.patch` on top. Not alone** |
| The text of E4 | **PASS.** Nothing in it is wrong |
| `Borrow.lean` | **PASS WITH FINDINGS.** What it brings is right. I expect that it doesn't work on Windows, and it is silent in some cases where it should stop |
| "Written out whole it is the reviewed text" | **true**, and the same terms for Lean's kernel |
| "A program of edition 3 behaves as before" | **true, and about the real text of E3**, with one gap in its check |
| The seven operations beside the evaluator | **PASS**, 0 differences in 5,468 starts |

## Still open

1. **Run it on Windows.** The command takes the library's name from a path, splitting at `/`. With `\` in that path the build stops at the first borrowed file; I tried this on Linux. That Lean gives `\` there on Windows is INFERENCE. Mended in `MEND.patch`.
2. **A reader for `MEND.patch`.** It is mine and nobody else has read it: some 20 lines of `Borrow.lean`, 8 of `Real.lean`, a new check 7, two lines of the README. With it E4 has the very same terms.
3. **The author:** `division_event` says less than its words. It doesn't say that the two numbers are the quotient and remainder of the operands. The text itself is right.
4. **Owner:** a frozen edition can't be mended for a new Lean. The way out works (E4 written out builds alone), but the comparison with E3 is lost from then on.

## What was found

- **`borrow`** ([2](2-BORROW.md)): 37 small cases; 25 went as they should. Silent ones: a `reading` that hits only text that isn't borrowed, a short name that occurs twice, declarations without a name under `definitions`, a declaration forgotten between two borrows. None of these does harm in E4 today. The first three are mended.
- **The same text** ([3](3-WHOLE.md)): written out by a script of my own, 35 of 37 files are equal; the other two were changed on purpose and have the same code. Built without `borrow`, all 5,122 constants are the same.
- **The theorem on edition 3** ([3 and 4](3-WHOLE.md)) covers refusals, names, prices, schedules and the checks before entry. It leaves out the reader of documents, the profile's name, the lines of the record and the digits read. **The gap:** some of its sentences use today's rules for names, which nothing compared with E3. They are the same today, but a planted change in the earlier rule passed every check.
- **The statements named by the author** ([5](5-STATEMENTS.md)): as strong as their words, but for `division_event` and one sentence in `Real.lean`.
- **The seven operations** ([starts/RESULT.md](starts/RESULT.md)): prices, refusals, names and digits read. 926 starts are paid to the last unit. Six faults planted in the evaluator, all seen.
- **My faults** ([7](5-STATEMENTS.md)): 18, of which **7 went unnoticed**. Most are statements that say less, with a mended proof. The new check 7 pins all 625 statements; with it and the mended `Real.lean` six of the seven are noticed. The seventh, a weakened `Real.lean`, is noticed by the author's `faults.py`.
- **Later** ([8](8-LATER.md)): an edition that changes an old rule loses the theorem, whichever way is taken. A reader who wants one whole text needs Lean, or `tools/expand.py`.

The author's own checks 1 and 3 to 6 pass here, with the numbers that the author gives.

**Not blind:** the list of demands ([1](1-GUARANTEES.md)) was pushed before I opened the author's branch. The starts were made by a subagent that had seen two of the author's documents as examples of the form. Its price model comes from the author's `OPERATIONS.md`, so the evaluator is the independent side, not that model.

## NOT RUN

Windows and macOS; a proof checker other than Lean's own; a newer Lean; a fifth edition; the author's 34 faults, but for one; the evaluator's locked and probe builds, and OCaml 5.5.2 (4.14.1 was used); its limit of 8,000,000 digits; paid shifts above 1,023 places; `--earlier` with the later operations; borrowed text with `reading` in several editions one after another.

Lessons: a check that looks things up by name must stop when a name isn't there; my own first mend of `Real.lean` skipped `oldRule` silently, and only the planted fault showed it.
New ideas: PROPOSED (1) pin a digest of every theorem's statement, as in check 7, also for the Lean text of edition 3 from outside its folder; (2) compare two builds as terms (`tools/terms.lean`) whenever a text is moved or generated, instead of comparing texts; (3) let CI build E4 on Windows once before an edition is frozen.
