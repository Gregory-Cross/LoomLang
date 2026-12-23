From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:43:59-06:00

# Dot card 0376 · Loom · Is this quadratic form always positive? Evidence for both answers

**Why.** A quadratic expression in several unknowns is positive everywhere exactly when it can be written as a sum of squares with positive weights, and that sum is the proof. If it isn't, one point where it falls to zero or below settles it. Both kinds of evidence are short and use only fractions. Many proofs of inequalities come down to this.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/OUTPUT_BINDINGS.json` | `02ea2ccd988fd733055e45419258b74afa8a48114f44b28a120132427183adb5` | integer matrices; your branch `dot/0354-integer-matrices-in-normal-form` at `20d216a95e0e00b9d107ebb5502d238cebceefce` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: a symmetric matrix of integers, and either the weights and the triangle of fractions, or a point. Separate the claims exactly: positive everywhere except at zero; nowhere negative; neither.
2. The proofs with every case: no unknown at all, a zero on the diagonal, a matrix that isn't symmetric, a point that is zero.
3. The theorem that one of the kinds of evidence always exists, proved or with a source that you opened.
4. The price as a function of size and digits, proved as a bound, then compared with runs.
5. Ten forms, among them those of the root systems A, D and E, up to the largest that fits ten million work.
6. An application: three inequalities from school, each proved by a certificate of the checker, with the step from the inequality to the form written out.
7. At least 200 wrong certificates, among them forms that are positive on all small whole numbers and still not positive.
8. A page of at most 80 lines.

**Give.** Branch `dot/0376-always-positive-with-evidence` from the base, holding only `dot-deliveries/2026-12-23-DOT-0376-ALWAYS-POSITIVE-WITH-EVIDENCE/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the forms, the inequalities, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It proves one inequality by hand with the checker's evidence and tries to get a false one accepted.
