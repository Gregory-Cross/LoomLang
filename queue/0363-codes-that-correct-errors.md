From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:43:11-06:00

# Dot card 0363 · Loom · Codes that correct errors, with evidence for their distance

**Why.** A linear code is a small table of zeros and ones. How many errors it can correct depends on one number, its smallest distance. That it isn't larger is shown by one word; that it isn't smaller is a statement about all words. For small codes a program can go through them all, and for larger ones a good argument saves most of the work.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/OUTPUT_BINDINGS.json` | `02ea2ccd988fd733055e45419258b74afa8a48114f44b28a120132427183adb5` | your integer matrices in normal form; your branch `dot/0354-integer-matrices-in-normal-form` at `20d216a95e0e00b9d107ebb5502d238cebceefce` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: the table of the code, the claimed distance, one word that reaches it, and evidence that no word is shorter. Start with the plain way through all words. Then a way that needs less: what evidence, and why is it enough? Prove both.
2. Both answers: the distance is d; the claimed distance is too large, with the word that shows it.
3. The proofs with every case: rows that depend on each other, a column of zeros, a code with one word.
4. The price as a function of length and dimension, proved as a bound, then compared with runs.
5. Ten codes from the literature, among them Hamming's and Golay's, up to the largest that fits ten million work.
6. At least 200 wrong certificates.
7. A page of at most 80 lines: one code of length seven, one error corrected by hand.

**Give.** Branch `dot/0363-codes-that-correct-errors` from the base, holding only `dot-deliveries/2026-12-23-DOT-0363-CODES-THAT-CORRECT-ERRORS/`: REPORT.md with the verdict and its limits first, the checkers, the proofs, the codes, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It corrects one error by hand and tries to get a distance accepted that is too large.
