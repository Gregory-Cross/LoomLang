From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:39:12-06:00

# Dot card 0307 · Loom · Records with the new names of values, from the old ones

**Why.** Decided: in edition 3 the k-th value formed in a run is value k, whether or not an equal one was formed before or stands in the document; nothing is kept about a dead value, and the member `interned` goes. Runs change in no other way. We need the expected records before anybody changes the evaluator, from an author who won't write that change.

**Goal.** A program that turns an evaluator record of today into the record under the new rule, and expected records for a set of starts. Your workshop from card 0302 is the tool here: runs count as "run on Linux by Dot". If the workshop isn't finished, do the rest by reading and mark the runs NOT RUN.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `720e3eff58218c4d8f16a2dd2a48c354ead819cf1a557a25ee48aaa6b5701588` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0288-NAMES-BY-ORDER-OF-FORMING/REPORT.md` | `a7fcba5894a981f44593ccd3e7061623c46673c478636b20e38dcc1efe887dd6` | your translation of names; your branch `dot/0288-names-by-order-of-forming` at `3fe11db71e5e1a947c3bc4f62e2a086c4b30f12a` |
| `dot-deliveries/2026-12-22-DOT-0294-WHOLE-RECORDS-FROM-THE-PAGES/REPORT.md` | `fc7f73204e0bdcc2965ba8d8a1098f3e3d4930e8927c7a321d6c6315c407280c` | your whole records; your branch `dot/0294-whole-records-from-the-pages` at `805c49e4e688504ff9ec9fdeddb8f6cfe0f22c0b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The translation as a rule in words, line by line and member by member: what changes, what stays, what goes. The pages' new wording isn't public yet: where its spelling matters, name your assumption and keep it in one place of the program.
2. A review of your card 0288 found one fault: its model numbers a visit when the evaluation of a site begins, but the evaluator does so when the event is ready. Correct it, with a start where a site is reached again inside its own children.
3. The program, written from the rule; it reads a whole record from its first line and refuses a part of one.
4. The way back: from the new record and the document the old record, byte for byte. That is the check that nothing was lost.
5. Run both ways over all documents of edition 3, 0281 and 0282: count the records, the values, and how often old and new name differ.
6. Expected records for 40 starts, chosen so that each member that shows a name occurs: equal values formed twice, a value equal to one of the document, zero, none and the empty tuple formed by a run, a value that dies and is formed again, stops at each point, rules.

**Give.** Branch `dot/0307-names-by-order-as-expected-records` from the base, holding only `dot-deliveries/2026-12-22-DOT-0307-NAMES-BY-ORDER-AS-EXPECTED-RECORDS/`: REPORT.md with the verdict and its limits first, the rule, the two programs, the 40 expected records with their starts, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes the records of five starts by hand and compares.
