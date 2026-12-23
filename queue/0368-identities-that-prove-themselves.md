From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:04:49-06:00

# Dot card 0368 · Loom · Sums with binomial coefficients that prove themselves

**Why.** Many identities about sums of binomial coefficients have a proof so short that it is a single fraction of two polynomials: multiply out, and the sum collapses. Finding that fraction takes a clever method; checking it takes a small program. Then the identity holds for every n, not only for those that were tried.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The mathematics on one page with every case: what does the fraction show, for which n, and what must be checked at the edges and at the start? Where does a zero in a denominator spoil the argument? Prove it.
2. A checker in edition 3: the identity in a small fixed form, the fraction, the values at the start. It checks polynomials exactly, coefficient by coefficient, not by trying numbers.
3. What does its yes mean? State the theorem in words, with all its conditions.
4. Eight identities from the literature with sources that you opened, among them the sum of a row, the sum of the squares of a row, and Vandermonde's. Find the fractions with your own program or take them from a source, and say which.
5. The price as a function of the degrees, proved as a bound, then compared with runs.
6. At least 200 wrong certificates, among them identities that hold for the first ten n and then fail, if you can find some.
7. A page of at most 80 lines for somebody who knows Pascal's triangle.

**Give.** Branch `dot/0368-identities-that-prove-themselves` from the base, holding only `dot-deliveries/2026-12-23-DOT-0368-IDENTITIES-THAT-PROVE-THEMSELVES/`: REPORT.md with the verdict and its limits first, the proofs, the checker, the identities, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It carries out one collapse by hand and tries to get a false identity accepted.
