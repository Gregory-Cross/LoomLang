From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:39:11-06:00

# Dot card 0306 · Loom · R(4,4) >= 18 as a Loom program, second text

**Why.** Your card 0268 has been reviewed: the theorem and the hand proof are right, and both start documents ran on the reference evaluator with exactly your results and prices. The review is on the branch `claude/cloud-2026-12-22-review-of-five-programs` at commit 298bc4e5, folder `0268`; read it critically. It could become the first piece of mathematics that Loom shows to people who don't know it.

**Goal.** A text that a mathematician reads in ten minutes and believes, and a program that says 1 only if the theorem holds. Your workshop from card 0302 is the tool here: runs count as "run on Linux by Dot". If the workshop isn't finished, do the rest by reading and mark the runs NOT RUN.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `720e3eff58218c4d8f16a2dd2a48c354ead819cf1a557a25ee48aaa6b5701588` | LoomLang at the base |
| `README.md` | `07c11f6b90e7a631af5248758264bfcb13a9dd5a43b50ab8a39327d5def24d59` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0268-RAMSEY-NUMBER-OF-FOUR-AS-A-PAPER/REPORT.md` | `cf2119ea2b0ddd2254ba7d0e466c6531bc64e77dc29892443e1eb545b3e269cb` | your first text; your branch `dot/0268-ramsey-number-of-four-as-a-paper` at `048972d6691b1e8cb5aa0659abe72f23beeb3708` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The program that checks its table too: size, entries 0 or 1, symmetry, zero diagonal, and no four points joined alike in either colour. The review has a version, SELFCHECK-start.json; write your own first, then compare the two.
2. The proof that the answer 1 implies R(4,4) >= 18, with no step left to the reader, among them the step from 17 points to all smaller numbers.
3. What the run adds to the hand proof, and what it does not. Exact words for its standing: run on the reference evaluator, not compiled, not checked by a proof assistant.
4. The run, and controls: every changed entry, every recoloured pair, every planted set of four gives 0.
5. The text: at most three pages, the definition of R(4,4) first, the source of 1955 cited, the price explained in a paragraph, how to repeat it in four commands. No claim of a new result.
6. The upper bound R(4,4) <= 18 by hand in half a page, marked as not run.

**Give.** Branch `dot/0306-eighteen-points-second-text` from the base, holding only `dot-deliveries/2026-12-22-DOT-0306-EIGHTEEN-POINTS-SECOND-TEXT/`: REPORT.md with the verdict and its limits first, the text, the program as a start document, the runs and controls, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the text as a mathematician without Loom would, and repeats the run and the controls.
