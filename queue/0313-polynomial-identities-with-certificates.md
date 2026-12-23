From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T22:39:55-06:00

# Dot card 0313 · Loom · Polynomials, and identities that check themselves

**Why.** Many results in mathematics end in a polynomial identity that a machine can check: a sum of squares that proves an inequality, or a combination that proves that equations have no common solution. Loom can check these exactly, with a price and a record. We want a small library and examples that a mathematician would find worth showing.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `feefe95b36d9004145eb0fa0bf2057ff9417573e`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `fe06e7fe3090f32df443266b1cc187b2a224127dbc62f1ef664cbb8e615fe348` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | your integers; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |
| `dot-deliveries/2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3/OUTPUT_BINDINGS.json` | `ea20c9dbd444ceea5b3cb8d13559c26f02cbe35912810ef72973d0440e44adf7` | your fractions; your branch `dot/0310-fractions-in-edition-3` at `4152aa339e7b883517df1702ce2631219f8de61e` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The carrier: polynomials in up to three variables with integer or fraction coefficients, exactly one shape for each polynomial, zero included. Compare two forms (a list of terms, nested by variable) by the price of adding and multiplying; choose one and prove that shapes are unique.
2. The library: add, subtract, multiply, multiply by a number, evaluate at a point, compare for equality. Say for each what it promises for an input that isn't in the right shape.
3. A checker for sums of squares: given f and polynomials g1 to gk with positive weights, does f equal the weighted sum of their squares? Prove what the answer 1 establishes, and what it doesn't.
4. A checker for a Nullstellensatz certificate: given f1 to fm and h1 to hm, is the sum of hi times fi equal to 1? The same proof.
5. Examples with sources from the literature: at least three inequalities, among them one where the plain polynomial isn't a sum of squares but a multiple is (Motzkin's), and two systems without a solution. Name each certificate's origin or how you found it by hand; no general search program.
6. Predictions first, then runs: answer, work, construction, events. At least 100 wrong certificates that must be refused, each wrong in one coefficient, sign or exponent.
7. A page of at most 60 lines for a mathematician: one example from the statement to the record.

**Give.** Branch `dot/0313-polynomial-identities-with-certificates` from the base, holding only `dot-deliveries/2026-12-22-DOT-0313-POLYNOMIAL-IDENTITIES-WITH-CERTIFICATES/`: REPORT.md with the verdict and its limits first, the library and the checkers as start documents, the proofs, the examples, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks two certificates with a computer algebra system or by hand and tries to get a wrong one accepted.
