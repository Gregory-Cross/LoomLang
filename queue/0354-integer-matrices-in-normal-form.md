From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:48:15-06:00

# Dot card 0354 · Loom · Integer matrices in their normal form, with evidence

**Why.** Every integer matrix can be brought by row and column steps to a diagonal in which each entry divides the next. The diagonal answers questions about whole numbers that fractions can't answer: which systems have a solution in integers, and what a finite commutative group looks like. The two change matrices with their inverses make the answer easy to check.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED/OUTPUT_BINDINGS.json` | `f9085416d44e9c166e37e78b0a94dd904de0a9930c1eb7d2c77c7b0d6fe38056` | your integers and fractions; your branch `dot/0332-integers-and-fractions-corrected` at `9984198f342ce6d7a18d381538de1cb24ce93b9f` |
| `dot-deliveries/2026-12-23-DOT-0338-LINEAR-SYSTEMS-THE-PAGE-FOR-THE-PUBLIC/OUTPUT_BINDINGS.json` | `db594dfb99f2cece86e92a0318b39003ae6b1e2933acb0f9e70b93d8641500f0` | your page on linear systems; your branch `dot/0338-linear-systems-the-page-for-the-public` at `5f7f9f89442aa258ee9628528c847ed59cd9b40a` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: the matrix A, the diagonal D, the matrices U and V and their inverses. It checks U*A*V = D, both inverses, the divisions and the signs. Which of these checks could be left out, and why? Prove it.
2. The theorem that D is the only possible answer, proved or with a source that you opened; every case with zero rows, zero columns and a matrix without entries.
3. An application with its own small checker: a system of equations that has a solution in fractions and none in integers, with a short proof of that which can be checked.
4. The price as a function of the size and the digits, proved as a bound, then compared with runs.
5. Twelve matrices from a rule or the literature, found by your own program, up to the largest that fits ten million work.
6. At least 200 wrong certificates; which single check notices each?
7. A page of at most 80 lines, with one matrix of three rows that is followed by hand.

**Give.** Branch `dot/0354-integer-matrices-in-normal-form` from the base, holding only `dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/`: REPORT.md with the verdict and its limits first, the checkers, the proofs, the matrices, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows the example by hand and tries to get a diagonal accepted that breaks the divisions.
