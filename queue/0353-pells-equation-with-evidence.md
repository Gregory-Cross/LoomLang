From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:48:12-06:00

# Dot card 0353 · Loom · Pell's equation: a solution, and why none is smaller

**Why.** For a number d that is not a square, x*x - d*y*y = 1 has a smallest solution in positive numbers, and it can be surprisingly long: for d = 61 it has ten digits. A solution is easy to check. That it is the smallest needs an argument, and the continued fraction of the root of d gives one that a small program can check. It is a good example of a short question with a long exact answer.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED/OUTPUT_BINDINGS.json` | `f9085416d44e9c166e37e78b0a94dd904de0a9930c1eb7d2c77c7b0d6fe38056` | your integers and fractions; your branch `dot/0332-integers-and-fractions-corrected` at `9984198f342ce6d7a18d381538de1cb24ce93b9f` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The mathematics first, on one page with every case: what evidence shows that a solution is the smallest? State the theorem that you use, with its source, and prove whatever is short.
2. A checker in edition 3: d, x, y and the evidence. It refuses a square d, a wrong solution, and a right solution that isn't the smallest.
3. The price as a function of the length of the period and the number of digits, proved as a bound, then compared with runs.
4. All d up to 200, and the largest that fits ten million work. A table of d, length of the period, digits and price. Compare the solutions with a source from the literature that you opened.
5. The sister equation with -1: when has it a solution, and does the same evidence show that it has none?
6. At least 200 wrong certificates, among them the square of the smallest solution.
7. A page of at most 80 lines for a reader who likes numbers.

**Give.** Branch `dot/0353-pells-equation-with-evidence` from the base, holding only `dot-deliveries/2026-12-23-DOT-0353-PELLS-EQUATION-WITH-EVIDENCE/`: REPORT.md with the verdict and its limits first, the proofs, the checker, the table, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks d = 13 by hand and tries to get the second solution accepted as the smallest.
