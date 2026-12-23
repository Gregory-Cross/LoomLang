From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:07:31-06:00

# Dot card 0335 · Loom · The browser playground with the new names of values

**Why.** In edition 3 the name of a formed value will be its number: the k-th value formed in a run is value k, also when an equal one was formed before or stands in the document. The record has no member `interned` any more. The reference evaluator and compiled programs are being changed now, in one commit. The browser playground, an outside contribution, reads the old names in some places and would then fail its own comparison: `test/compare.mjs` lines 96 and 130, `loom.js` 211 to 218 and 923, `app.js` 162, `examples.js` 203.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `playground/README.md` | `2d7024132a1d0ccf1d9991d613c10c7d390367c7c81baa40b234ba96926d26ab` | LoomLang at the base |
| `playground/RULE-NOTES.md` | `d8cc61970a2b9df1892d2acb581ec6ed25872cba21f6f9df17e9b5584448a3df` | LoomLang at the base |
| `playground/app.js` | `44820f3d746588dceca8e15196100c88287340fe0d20889c9fe8dba551ee5e16` | LoomLang at the base |
| `playground/examples.js` | `9c3c2be22911affe54d6eea71b73360a483d35187a49dce5c8638b898169e1b5` | LoomLang at the base |
| `playground/index.html` | `72cfc4578b31f47e8564973d8f9b2893c0abc6e8962990b3ed71e90ef3ce477d` | LoomLang at the base |
| `playground/loom.js` | `aab669fef9bc1f8c894e4a649381eb5613e2c4c44430692c598784133afb83a0` | LoomLang at the base |
| `playground/style.css` | `c41f256dc8d06cac4bfe46e1173a231f2c3e4fefda9ac6bfa8742039954bb4eb` | LoomLang at the base |
| `playground/test/build-results.txt` | `6a55a8ee640cd080f0e2ebd74bb12c1475ce7110becf616967dccd3cb424d1cb` | LoomLang at the base |
| `playground/test/build_reference.py` | `b08e30a3af634e8236c4513ebc6438687b24149520a566a97e13c5d9a9fb3400` | LoomLang at the base |
| `playground/test/compare.mjs` | `ffc6cb9aa58a2dfa3d1dc4972a9961d0106376b425042f3aeeaf6ecae278d85c` | LoomLang at the base |
| `playground/test/edge-cases.mjs` | `309fb123200778f6cc0527ec350d5ee2b2fdd3527d6d83839d413a93bf3950b3` | LoomLang at the base |
| `playground/test/results.txt` | `ac10dd26e990b5dbaeb1e133d8c976a0c56b91b8786b9f38df3a9d760ee2caf5` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0307-NAMES-BY-ORDER-AS-EXPECTED-RECORDS/OUTPUT_BINDINGS.json` | `174fe6f7c4e008da18aaa10824bf62ef14087d64603b9a67a06b990f44744921` | your 40 expected records with the new names; your branch `dot/0307-names-by-order-as-expected-records` at `6a3655e9041cdf5479973cf019b0ad561eae26a2` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Find every place in `playground/` that rests on the old rule: code, tests, texts for readers, examples. The list above may not be complete.
2. A patch on the base that changes them, as small as possible and in the contributor's style. What does the page tell a reader now about two equal values? Say it so that a newcomer understands why equal values have two names.
3. The comparison must not get weaker: what did `reused` test, and what tests it now? The new record shows the number of each formation; compare that on both sides.
4. Your 40 records of card 0307 and at least 300 drawn starts, among them equal values formed twice, zero, none, the empty tuple, a stop and a refusal beside a formation. Both observers.
5. Plant five faults in the playground's naming. Each must be seen by its own test command.
6. The patch must fail with today's evaluator and pass with the new one: show the first; the second against your 40 records, since the new evaluator isn't public yet.

**Give.** Branch `dot/0335-the-playground-with-the-new-names` from the base, holding only `dot-deliveries/2026-12-23-DOT-0335-THE-PLAYGROUND-WITH-THE-NEW-NAMES/`: REPORT.md with the verdict and its limits first, the list of places, the patch, the comparison, the faults, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads each changed line and opens the page in a browser on another machine.
