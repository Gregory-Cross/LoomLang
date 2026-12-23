From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:03:41-06:00

# Dot card 0334 · Loom · The arithmetic faults that your last card left out

**Why.** Your card 0321 tested 3,000 pairs of programs and 125 variants, and eight new documents cover what the older set missed. It names kinds of faults that it left out. A test set is only as good as the faults that it was tried on.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0321-ARITHMETIC-FAULTS-IN-COMPILED-PROGRAMS/OUTPUT_BINDINGS.json` | `d13ffd9cdda88e29cebd7d89cc3e902e1bc12978e5a2985d73e22f87d290c52c` | your 125 variants and what you left out; your branch `dot/0321-arithmetic-faults-in-compiled-programs` at `7a377982c20fff4677209274e5b00cd17d7699fa` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The kinds that you named as left out, in wrong results and wrong records only: prices that are too low, a price checked against the wrong balance, a stop at the wrong event, a wrong name for a formed value, a refusal with the wrong reason. Say first how many places in the generated code and in the runtime each kind can occur in.
2. At least 100 variants, each with a proof that the variant really differs from the original program.
3. Which are noticed by the 132 documents with E3-N6 and your eight, and by which one first? For each that isn't: the smallest document that notices it.
4. Which variants can't be noticed by any start, and why? Prove it for each, or call it open.
5. The new documents in the form of the others, with expected records from the reference evaluator, five of them worked out by hand.

**Give.** Branch `dot/0334-arithmetic-faults-the-rest` from the base, holding only `dot-deliveries/2026-12-23-DOT-0334-ARITHMETIC-FAULTS-THE-REST/`: REPORT.md with the verdict and its limits first, the places, the variants, the table of what notices them, the new documents, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It repeats ten variants chosen by a rule and plants three of its own.
