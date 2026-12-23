# Two things made ready: the pages for visitors, and the proof patches

Written 2026-12-23T15:42:36Z, after everything else here was pushed. Base dcb7e1195994d6e46c964d49a40f652890a6df68.

| Part | Verdict | Install |
|---|---|---|
| One, the pages | **PASS**, ready to publish if the owner says so | `part-one/PAGES.patch`, SHA-256 893f6f615091393f98a8bb9a14ec49a4cf56f61872564253ae454c9bf902b3ba |
| Two, the proofs | **PASS**; a second reader for the additions first (PROPOSED) | `part-two/PROOFS.patch`, SHA-256 fa1ef13e14b2b217df3bea6bd13d4d973d3f288db205b15f5c5eda3c8a29b326 |

SOURCE: the patches don't depend on each other. Both also apply together on f2d9b04, the newest main when this was written, and the main checks pass there ([judge](judge/README.md)).

**For the owner:** publish the pages or not? See [OWNER.md](part-one/OWNER.md).

## Still open

1. **No real person** has tried the pages. All readers were AI sessions.
2. About 75 sentences of the pages are new. One other session has read most of them; the last dozen, written after the two readers, nobody ([OWN-WORDS.md](part-one/OWN-WORDS.md)).
3. The pages still have no example that shows what the *record* gives beyond the answer. That needs a program that checks a record against its start.
4. In the proofs, `Solves`, `behaves_iff`, the statements written out in `Checks.lean` and the changed checks are new. The joining session read `Behaves`, `Solves` and the proof about the remainder, and built and tried the rest; nobody else has read them.
5. The newest main says that the evaluator can also end with code 2 when storage runs out. The Linux script would then say `Refused:`. INFERENCE from main's text; three ways of using up memory or file space didn't bring it about, they all gave `No answer:`.
6. No check compares the prose of `THEOREMS.md` with the Lean text. Whoever changes a definition, its proofs and `Checks.lean` together is stopped only by a reader.
7. Outside sections 13.1 and 13.7, `DESIGN-EXPLAINED.md` has line citations that have moved.

**NOT RUN:** Windows and macOS (commands only read; the pages say so); Firefox and Safari; the pages as GitHub draws them; a clone from GitHub that has the pages; `apt-get` on an empty system; the released Lean binary; a proof checker other than Lean's own; the five proved programs with an interruption.

## Part one: what was found

SOURCE. One patch, 18 files, the four older pages included. The two versions differ in 54 places; mostly the reviewed wording came back, since it was clearer and is true ([SENTENCES.md](part-one/SENTENCES.md)). The page on endings was written anew.

Every printed command was followed in an empty folder on today's evaluator, with `git clone` led to a local clone that has the patch: 7 of 7 shown outputs agree to the byte, and 3,090 checks of numbers came out as expected ([CHECKS.md](part-one/CHECKS.md)). Repaired:
- The command that runs all test sets broke off at the last set on today's main, in both earlier versions.
- 904 runs are now 936.
- An evaluator that broke off was shown as `Refused:`.

Two readers who knew nothing ([READERS.md](part-one/READERS.md)): the programmer wrote two programs by hand from the pages alone, and both ran at once with the exact result and price said beforehand. The other asked why one should price every step, and why 36; both are now answered on the front page.

Private things: the patch adds none. The names in it are public on main already.

## Part two: what was found

SOURCE. What the definition must say was written down and hashed before the patches were opened ([MEANING.md](part-two/MEANING.md)). `Behaves` says it, with one gap: a program that Loom refuses could satisfy it, and Lean proved that one does. The added `Solves` closes this, and all five proved programs now have it.

Built from nothing with Lean 4.34.0, without a warning. The release download wasn't reachable, so Lean itself was built from the source of that tag. The theorems rest on Lean's three usual axioms; no `sorry`, no native step, and the kernel check of all files passes. 1,939 runs of the five programs on the evaluator agree with the theorems.

Five wrong programs: Lean proves for each that it doesn't satisfy the claim. Of 36 planted faults 35 were noticed; the other is number 6 above. The first reader's corrections: two taken, two not, with reasons ([PROOFS.md](part-two/PROOFS.md)). For somebody who doesn't know Lean: [TEN-LINES.md](part-two/TEN-LINES.md).

## Who did what

Two separate sessions made the parts. A third joined them: it read the pages and the main definitions, started the two readers, made the repairs after them, built the proofs again, wrote one claim out in its own words and proved it, and tried both patches on the newest main. The planted faults, the wrong programs and the 1,939 runs are taken from the second session's logs.

Lessons: run a page's commands again on the day it is published; a script that two reviews had passed broke because the evaluator under it had moved.

New ideas: PROPOSED (1) run `part-one/checks/follow.py` in the installer after each change of the evaluator, so that pages can't go stale; (2) ask a reader to foretell a result and its price and then run it, which tests a page better than asking whether it is clear; (3) for each new definition in Lean, prove one bad thing that still satisfies it, which is how the gap in `Behaves` showed.
