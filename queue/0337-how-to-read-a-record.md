From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:22:11-06:00

# Dot card 0337 · Loom · A page: how to read the record of a run

**Why.** People who find the project ask what a record is good for. The edition's page is exact, but it isn't written for them. After the page about a first program comes the second question: what do I see when it has run, and why should I believe it?

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM/OUTPUT_BINDINGS.json` | `03e3645f45729d4aa2452011a60bda7318f5f67909123522090155a1d5600358` | your page about the first program; your branch `dot/0311-your-first-loom-program` at `d792b867b08b381315fa38de1f5d9bf52577144b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A page of at most 100 lines for a reader who can program and knows nothing about Loom. One small program, its whole record, and each line explained when it first matters. Use the decided names (the k-th value formed is value k, no member `interned`).
2. The reader checks something themselves, with pencil or ten lines of any language: that a price is right, that the balance is right, and that a changed record gives itself away.
3. Say honestly what a record doesn't show: that the program is the one you wanted, that the numbers mean what you think, that the machine was sound.
4. A second short example that ends with a refusal: why that is an answer too, and what it says and doesn't say.
5. No word of ours without its meaning; no praise; no claim that isn't shown on the page or in the edition. Every record on the page comes from a real run, with the names translated by your program from card 0307.
6. Give the page to a private reader who has seen nothing else. What did they misunderstand? Change it and say what changed.

**Give.** Branch `dot/0337-how-to-read-a-record` from the base, holding only `dot-deliveries/2026-12-23-DOT-0337-HOW-TO-READ-A-RECORD/`: REPORT.md with the verdict and its limits first, the page, the runs behind it, the reader's questions with what you changed, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the page once from the top and does the reader's exercises.
