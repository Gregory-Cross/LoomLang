From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T22:20:49-06:00

# Dot card 0310 · Loom · Fractions as a library of edition 3

**Why.** With integers in place, exact fractions are the next step: linear systems, probabilities and certificates all need them. They need no new event of the evaluator, only a library. The question is which form is cheapest and still gives each number exactly one shape.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | your integers; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The carrier: an integer of 0303 over a natural that is at least 1, in lowest terms. Prove that each fraction has exactly one shape, zero included.
2. The library: from an integer, negate, add, subtract, multiply, compare, one over x, divide, and reading of a pair that is not in lowest terms. Division by zero gives an answer that says so and never a wrong number; propose which one, in line with the integers, with two other choices and what each would cost.
3. The greatest common divisor in edition 3's own events, with a proof that it ends, and its price as a function of the two numbers.
4. Two ways to add many fractions: lowest terms after each step, or only at the end. Prices of both for sums of 1/k, k = 1 to n, as far as the limits go. When is which cheaper?
5. A checker: given two fractions and a claimed sum or product in lowest terms with a witness (Bezout's numbers), is checking cheaper than computing? Give the prices.
6. At least 300 starts with predictions made first, then run: answers, work, construction. Wrong inputs too: denominator zero, not in lowest terms, a negative zero. What does each function promise there?
7. An example that a mathematician would like: solve a small linear system with fractions exactly and check the solution in the program itself.

**Give.** Branch `dot/0310-fractions-in-edition-3` from the base, holding only `dot-deliveries/2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3/`: REPORT.md with the verdict and its limits first, the library as a start document, the proofs, the table of prices, the starts with predictions and results, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It works out the prices of ten calls by hand and tries to find a fraction with two shapes.
