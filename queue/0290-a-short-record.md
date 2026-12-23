From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:00:07-06:00

# Dot card 0290 · Loom · A short record for long runs

**Why.** A run writes about 3,000 bytes for each paid event. A job with a hundred million events writes 300 gigabytes, and nobody reads them. One wants a record of a few lines that is still worth something.

**Goal.** The design of a short record, with an exact statement of what one may conclude from it.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `docs/spec/evaluator/OUTCOME.md` | `04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd` | LoomLang at the base |
| `docs/spec/evaluator/RESULT.md` | `a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does the full record allow a stranger to check, and with how much work? List the claims one by one.
2. At least four forms of a short record, among them: ending and prices with a hash of the full record; hashes at regular distances, so that a part can be run again alone; the state at such places, small enough to continue from; counts by kind of event.
3. For each: its size, what it proves without running anything, what it proves if one piece is run again, and what a wrong or dishonest maker could hide. Say plainly where only running again helps.
4. The state from which a run can be continued: what belongs into it, how large is it, how is it written so that it is unique?
5. Your recommendation, as a text in the form of the page OBSERVATION: the lines, their members, the order, the hash with the exact bytes that go into it.
6. A model: full record, short record, and a checker that confirms a chosen piece; ten runs; eight kinds of tampering, each noticed or listed as not noticeable.
7. Which parts of the runtime would change, and what does writing the short record cost in time?

**Give.** Branch `dot/0290-a-short-record` from the base, holding only `dot-deliveries/2026-12-22-DOT-0290-A-SHORT-RECORD/`: REPORT.md with the verdict and its limits first, the comparison, the text, the model with the checker, the table of tampering, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It tries to deceive the checker and estimates the cost in the runtime.
