# Review of the pages for visitors and of two proofs

Written 2026-12-23T11:27:33Z, after everything else here was pushed. Base 3208040f. Reviewed: dafa665b (pages), f37773e8 (proofs), e907dbfa (the Lean text under them).

| Part | Verdict | Apply |
|---|---|---|
| One, the pages | **PASS WITH NITS** | `part-one/corrections.patch`, after `newcomers.patch` |
| Two, the proofs | **PASS WITH NITS** | `part-two/PAGE.patch`; for the text of every program `part-two/lean-text.patch`, then `part-two/proved-general.patch` |

**For the owner: yes, the pages can be published now, if the small corrections go in with them.**

## Still open

- No real newcomer has tried the pages. Both my readers were AI sessions.
- Both readers missed one example that shows why the priced *record* is worth having. That needs the program that checks a record, which isn't in the repository.
- The box "About to change" on the page about records rests on an owner decision whose record I haven't seen. `after-names.patch` still applies after my corrections.
- `lean-text.patch` proposes a new definition, `Behaves`. It needs a reviewer who isn't its author. After it, the proofs' own `Audit.lean` and `check.py` need small updates.
- NOT RUN: Windows, macOS, Firefox and Safari for the pages; for the proofs a kernel other than Lean's own, the recorded Windows image, runs with an interruption, and the authors' `check.py`, `evaluate.py` and `Audit.lean`.

## Part one: what was wrong

SOURCE, each one run. Three sentences are untrue: that a run stops when its allowance is used up (it stops when the next price isn't covered); that no refused run replaces the record (one kind does); that none always costs less than an answer (a `get` outside a tuple costs the same). The Linux helper answered a loop that never ends with an empty "Refused:". Unsaid: the entry can't have rules, edition 3 has no multiplication, fractions or text, and the "independent review" was by another AI agent.

Everything else held: all commands on a new Ubuntu 24.04, the browser way in Chromium, all numbers, 1,078 checks of my own, 120 links. The programmer met every goal and predicted every price rightly. The other reader took it for "an honest research experiment" and nothing to rely on, which is true. [Review](part-one/PAGES-REVIEW.md) · [every sentence](part-one/SENTENCES.md) · [what may be told](part-one/MAY-BE-TOLD.md)

## Part two: what was found

SOURCE. The Lean statements say what the page says, for every input and every grant. No hypothesis is empty. The proofs rest on Lean's three axioms, with no shortcut, also in what they import. The program in the theorem is the one in the start document. On the evaluator 246 inputs in 2,166 runs gave the predicted answer, price and cut, without a difference. Eleven changes that should break a proof did.

The nits are in PAGE.md: the cost "grows like" m·(log m + log S), where only "at most" is proved (two orders of the same fields cost 24,445,442 and 373,442); `none` with a price for inputs that Loom refuses before a run; two smaller wordings. A reader should also know that the exact price of the sum is written with the price table, so a wrong table would not break that theorem. Only the comparison with the evaluator guards it. [Review](part-two/PROOFS-REVIEW.md)

## Who did what

Part two was read by a separate session that didn't see the pages. I read part one, then judged part two: I rebuilt both texts from clean copies (no warning), printed the axioms of eight main theorems, saw Lean refuse a price that is wrong by one, recomputed the prices above with my own code, and repeated the 2,166 runs on my own build of the evaluator with the same log. The audit of all theorems, the 17 changes and the text's own checks I took from the reader's logs.

Lessons: check the ending that nobody planned (a loop that never ends, a grant used up exactly); all three untrue sentences and the helper's fault were at such edges, while every number in the middle was right.

New ideas: (1) `linux-quickstart.py`: show the value of each step in the table, since the record has it and a reader missed it; (2) the proofs: pin a few prices as plain numbers in every proved program, as `Parity.table` does, so that a changed price table breaks a proof; (3) audits in Lean: run `leanchecker` beside the axiom audit, because a theorem added without the kernel passes the audit alone. All PROPOSED.
