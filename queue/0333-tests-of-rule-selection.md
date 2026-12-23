From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:03:39-06:00

# Dot card 0333 · Loom · Rules: tests of the way a rule is chosen

**Why.** Rules of edition 3 are tried in written order, from the first rule again at each activation; a head is read position by position. A review found that no known start has a head that fails at the third position or later, and other gaps are known: the restart at rule zero, two rules that both fit, the fields read in order. Compiled programs with rules are being built now; these tests must stand before them.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-numbers-and-names` at commit `49224190e50102f079fb90483c25c8ca452975d9`:
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/REPORT.md`, SHA-256 `d39dfc36594904f415b5cd5a3bf42a1ac9572a50d1a133e5200f1cc07c3e5de4`
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/0308/REVIEW.md`, SHA-256 `38eb61e3e2c45c89fca436a24db2d70ed4e772958f766d206a8d0dbec54674b6`
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/0308/probe.py`, SHA-256 `72b01566b32a02661f2787c0479ee965796e74f7d3f8b68e9a2ce66c85543486`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0308-THE-STARTS-THAT-WERE-NOT-BOUND/OUTPUT_BINDINGS.json` | `bea5fa3ed03c09c7d4098e1c83947913f3d07ed0402f24c04df002090fb46311` | your bound starts; your branch `dot/0308-the-starts-that-were-not-bound` at `54afde6908f950a3e04bb71f67ac324bbdac1ee3` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. From the page alone, a table of everything that can happen while a rule is chosen: which position fails, on what (another number, another tag, another shape, a wrong number of arguments), which rule fits, no rule fits, two fit, a rule leads to the same head again.
2. For each line the smallest start, with the whole expected result, events and prices written down BEFORE you run anything. Both observers.
3. Run them on the reference evaluator. Where a result differs from your expectation, say whether the page, the evaluator or you are wrong.
4. For each line a stop and a refusal in the middle of choosing: what has been paid, what does the record show?
5. Plant 25 faults in the choosing of rules in a copy of the evaluator. Which starts notice which fault? Keep the smallest set that notices all; no start is dropped that alone tests a line of the table.
6. Which lines does the page leave open, or say in a way that two readers can take differently?

**Give.** Branch `dot/0333-tests-of-rule-selection` from the base, holding only `dot-deliveries/2026-12-23-DOT-0333-TESTS-OF-RULE-SELECTION/`: REPORT.md with the verdict and its limits first, the table, the starts with expected records, the faults with what notices them, the open lines, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes down the expected record of five starts before opening yours.
