# The Lean text of edition 3: second reader, and one repair

Written 2026-12-23 16:53 UTC, after everything else here was pushed. Base: main 93fdc265e41a1e910689d3c11165d84f41b45463, still the newest main then.

**Verdict: `ALL.patch` can go in once another reader has read my lines (list below).** SHA-256 f22b6774f52feeb3365be1a6ad6b4ada3e6549b865fd41b27d97cc6573ba6ac1. It is the four parts in
`parts/`, to be applied in order, each a commit of its own.

| Part | Verdict |
|---|---|
| 1 · PROOFS.patch, unchanged | **PASS.** `Solves`, `behaves_iff` and the proofs are right. Three holes in the checks and some sentences that say too much, all put right in part 2 |
| 2 · corrections | author's verdict only: needs a reader |
| 3 · the reader of documents | author's verdict only: needs a reader. The four documents are refused now, and two more with the same fault |
| 4 · new theorem after dot/0424 | the contributor's theorem is **right**; taken in a stronger form, which needs a reader |

**Still open**
1. Parts 2 to 4 have been read by nobody but me.
2. A refusal agrees even if the two sides refuse for different reasons; only the number of grounds is compared.
3. Whoever changes a definition, its proofs and Checks.lean together passes every check. No check compares the prose of THEOREMS.md with the statements.
4. That the rules suffice for every finished run isn't proved.
5. The test set is sealed for an older page and must be sealed again for today's.

## What was found

- **The meaning** ([MEANING.md](MEANING.md)). I wrote mine down and pushed it before opening the patch ([OWN-WORDS.md](OWN-WORDS.md)). `Solves` says all of it but one thing: what a schedule does. That is now proved: with any
  grant and any schedule the run returns the right value, is refused for want of grant, or is interrupted. No other value ever comes out.
- **Something wrong that satisfies it?** Only through the task: if the coding of the input already holds the answer, or the task asks too little. None of the five programs does that. **Something right that doesn't?** Only a program
  that answers by failing on purpose; that there is no other is now a theorem.
- **The checks.** Of my ten faults 7 were noticed before, 10 are now. The folder's own list: 37 of 37.
- **Build.** With the released Lean 4.34.0, which could be downloaded here. 1268 theorems, on no more than Lean's three axioms; no `sorry`, no native step.
- **The four documents** ([RUNS.md](RUNS.md)). The cause wasn't the reader but Lean's function for reading lines, which silently replaces wrong bytes. No theorem was changed.
- **Both sides**: 430 documents, 2,800 drawn programs and 3,000 documents with altered bytes, no difference left. A planted mistake that needs a second visit was found by the drawn programs only, not by the 430 documents.
- **What Lean leaves out**: most of the record. It has the paid events, the end and the sample.
- **THEOREMS.md**: "one that never ends" wasn't proved and contradicts theorem 1. A mathematician would most likely take too much from theorem 1 itself: runs end because the grant is finite, not because programs do. Both now say so.
- **The page of dot/0424**: sentence 14 promises too much (it names neither inputs nor coding, nor that runs are uninterrupted). PROPOSED: don't take the page in.
- **Pins** made again: both digests are unchanged, so `pins.json` is too.

## My lines that need another reader

- `Rules.lean`: `runs_without_schedule`, `Solves.any_run`, `exists_solves_iff`, `bodyStart`, `runs_iff_body`, `finished_enters_body`: the statements (Lean has checked the proofs), and the longer comment at `Solves`.
- `Checks.lean`: the added examples, above all the two on the greatest common divisor. Do they say what a person means?
- `Decode.lean`: `documentOfBytes`, its comment and `documentOfBytes_ok`. `Main.lean`: `byteLines`, for which nothing is proved.
- `compare.py`: `TEXTS` and `texts`. `faults.py`: three new faults. `Audit.lean`: five names.
- THEOREMS.md, README.md, CHOICES.md 17: every changed sentence. `tools/draw.py` and `tools/both_sides.py`, if the runs are to be relied on.

## NOT RUN

Windows and macOS; the recorded Windows image of the evaluator; a proof checker other than Lean's own; the five proved programs with an interruption on the evaluator; documents near 8,000,000 bytes; the drawn programs on main before the repair;
`compiler/check_pins.py` beyond its start (it wants the Windows tools and ended INCOMPLETE; the patch touches no compiler file). I used no subagents: the parts hung together too closely.

Lessons: a library function that turns bytes into text may repair them silently, so check bytes before they become text; and a comparison in which nothing was compared must fail (my own first said "0 differences" when no Lean run had started).
New ideas: PROPOSED (1) run a few thousand drawn programs beside the fixed set after each change of the evaluator, since they reach second visits that the set doesn't; (2) for each definition that is to capture a word, prove the theorem that nothing right is left out, as `exists_solves_iff` does; (3) prove that every finished run can be put together from the rules, beginning with `runs_iff_body`.
