From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:18-06:00

# Dot card 0341 · Loom · Reading and packing long numbers in the reference evaluator

**Why.** Your decimal writer is 5.6 times faster at 131,072 binary digits. You found that packing the digits of a value and reading decimal text now cost most of a long run. With multiplication, numbers of this length become ordinary. The reference must stay exact and easy to read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

All files under `reference/ocaml/` at the base are inputs.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0328-DECIMAL-TEXT-OF-LONG-NUMBERS/OUTPUT_BINDINGS.json` | `91ad4143ca7214c1ec662c46aeff7fbfb538cd036df9475e519447cafa161c38` | your faster decimal writer; your branch `dot/0328-decimal-text-of-long-numbers` at `85183d220c4f61a8ab3dd1812a1d389b1034134e` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Measure again with your writer in: which part takes how much at five lengths, and how does each grow?
2. For the reader of decimal text and for the packing: the simplest exact way that is much faster, at least three ways compared for each, no outside library.
3. A proof for each on a scale that a reader checks in ten minutes, zeros at the front and in the middle included.
4. Same bytes on all suites of `run.py`, and 10,000 numbers around powers of two and ten against another program.
5. One patch for each part, so that they can go in one by one, and the times before and after. A small number must not become slower by more than the spread.
6. What is then the longest number with which a program of ten steps ends within five seconds?

**Give.** Branch `dot/0341-reading-and-packing-long-numbers` from the base, holding only `dot-deliveries/2026-12-23-DOT-0341-READING-AND-PACKING-LONG-NUMBERS/`: REPORT.md with the verdict and its limits first, the measurements, the patches, the proofs, the comparisons, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the proofs and tries ten numbers that it chooses itself.
