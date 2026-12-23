From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:39:07-06:00

# Dot card 0303 · Loom · Integers in edition 3 as two rows of numbers

**Why.** It is decided how Loom holds an integer: as a value of one choice with two cases, one for 0, 1, 2, ... and one for -1, -2, -3, ...; -3 is place 2 in the second row, counted from 0. Every value of the form is an integer, each integer has one form, and zero exists once. Your card 0260 used a sign and a size; this replaces it. The remainder of a division is never negative; division by zero gives the pair (0, number), as for the naturals.

**Goal.** The library for it in edition 3, with proofs and prices. Your workshop from card 0302 is the tool here: runs count as "run on Linux by Dot". If the workshop isn't finished, do the rest by reading and mark the runs NOT RUN.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `720e3eff58218c4d8f16a2dd2a48c354ead819cf1a557a25ee48aaa6b5701588` | LoomLang at the base |
| `docs/spec/evaluator/MATCH.md` | `d5662dc949639079f631f466d3e6c00e6bbb893b61764f573a61aaac7a7934d8` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0260-INTEGERS-WITH-A-SIGN/REPORT.md` | `ff62dbf796f0d337deefe59b6e99ba035fd19f194d20cb312f8b42613938a257` | your integers with a sign; your branch `dot/0260-integers-with-a-sign` at `215c78f160533fabd2a12a892bfc7c5932b2d6a1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The choice, and definitions for: from a natural, negate, add, subtract, compare, multiply, divide with remainder, size. Use natural operations of edition 3 only; where one is missing, define it as you did in 0260.
2. For each: the statement in the integers and a proof from the pages, by cases on the rows. State every place where a natural subtraction could stop at 0 and why it doesn't matter there.
3. The division with all four pairs of signs: a = q*b + r with 0 <= r < |b|, proved unique.
4. Prices: work and construction of each operation as formulas in the widths, and beside them those of 0260.
5. Start documents: every pair from -6 to 6 for each operation, long numbers of 40 digits, zero in each place; run them, and compare with your predictions made before.
6. A checker for a claimed result of a division (a, b, q, r) that is cheaper than the division, with its proof.

**Give.** Branch `dot/0303-integers-as-two-rows` from the base, holding only `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/`: REPORT.md with the verdict and its limits first, the library as start documents, the proofs, the table of prices, the frozen predictions and the runs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks the proofs, writes its own version of two operations, and runs a selection.
