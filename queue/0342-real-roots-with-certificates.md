From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:21-06:00

# Dot card 0342 · Loom · How many real roots, with a certificate

**Why.** Counting the real roots of a polynomial with whole coefficients is exact work that people often do with rounded numbers and then have to trust. A chain of polynomials (Sturm) proves the count. This is an example where exactness is the point.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0313-POLYNOMIAL-IDENTITIES-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `438bc77644c8a9afa368fe674716dbe571f766e541bbd813b7831034f4b1e44d` | your identities of polynomials; your branch `dot/0313-polynomial-identities-with-certificates` at `a7a1544a3acd4916ce084b706a8111048a3ff4fe` |
| `dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE/OUTPUT_BINDINGS.json` | `1f202b4a9680e63e9b790c3728b8a1fdd4b75673d2170255277cfc95ae433f12` | your example with two kinds of answer; your branch `dot/0317-linear-systems-as-first-public-example` at `df64f5bc28ae9bde4d3bb1dbfc38f39e9511d7e1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: a polynomial with integer coefficients, an interval or the whole line, a chain with the multipliers of each step. The answer is the number of different real roots. The program checks each step and the signs; it finds nothing itself.
2. The proof of what the answer establishes, complete enough for a student: repeated roots, a root at an end of the interval, a constant polynomial, a leading coefficient that is negative.
3. Which form of the chain is cheapest, with which growth of the coefficients? Compare at least two.
4. Twenty polynomials, among them one where rounded arithmetic gives a wrong count: show it.
5. At least 200 wrong certificates, one change each, at least half of them for claims that are false. One that is accepted must be right for another reason; say which.
6. The price with today's operations and with the coming multiplication, proved or measured. A page of at most 90 lines.

**Give.** Branch `dot/0342-real-roots-with-certificates` from the base, holding only `dot-deliveries/2026-12-23-DOT-0342-REAL-ROOTS-WITH-CERTIFICATES/`: REPORT.md with the verdict and its limits first, the checker, the proof, the polynomials, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It counts the roots of three polynomials by hand and tries to get a wrong count accepted.
