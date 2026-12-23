From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:23:36-06:00

# Dot card 0360 · Loom · Polynomials that do not factor, with evidence

**Why.** That a polynomial with integer coefficients factors is easy to show: give the factors. That it doesn't needs an argument. Often a prime number gives one: divide all coefficients by it and look at the remainders. But for some polynomials every prime fails, although they don't factor. An honest checker says which argument it has accepted.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0342-REAL-ROOTS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `af1a232c6e2783abd8de10cb6050a46951aac85421b4f3485fae7cb79c22aebb` | your real roots counted exactly; your branch `dot/0342-real-roots-with-certificates` at `7270d0d4687c0681de7fe606e77c50bba336e1d9` |
| `dot-deliveries/2026-12-23-DOT-0339-PRIMES-CORRECTED/OUTPUT_BINDINGS.json` | `6d91b256c5a111fd6236368b8383a25488b3b1e6344f31f4ddb66456e2787b84` | your primes corrected; your branch `dot/0339-primes-corrected` at `5e1886627d89bf257516809f052d4f6551bc3f01` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The mathematics on one page with every case: Eisenstein's criterion, the reduction by a prime with evidence that the reduced polynomial doesn't factor, the comparison of the degrees from several primes. What exactly does each show, and over which numbers?
2. A checker in edition 3 for two kinds of answer: the factors, or one of these arguments. It checks the prime, too.
3. A polynomial for which every prime fails, with a proof that no certificate of the second kind exists; which further argument settles it?
4. The price as a function of degree and digits, proved as a bound, then compared with runs.
5. Twelve polynomials from the literature or a rule, among them cyclotomic ones, up to the largest that fits ten million work.
6. At least 200 wrong certificates, among them polynomials that factor.
7. A page of at most 80 lines for somebody in the first year of algebra.

**Give.** Branch `dot/0360-polynomials-that-do-not-factor` from the base, holding only `dot-deliveries/2026-12-23-DOT-0360-POLYNOMIALS-THAT-DO-NOT-FACTOR/`: REPORT.md with the verdict and its limits first, the proofs, the checker, the polynomials, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks one argument by hand and tries to get a polynomial accepted that factors.
