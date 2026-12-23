From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:22:08-06:00

# Dot card 0336 · Loom · Right and wrong records to test any record checker with

**Why.** The record of a run is meant to be checked by a program that shares nothing with ours. An outside contributor is writing such a checker, and we will want others. A checker is only as good as the wrong records that it has been tried on, and today everybody makes their own.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0307-NAMES-BY-ORDER-AS-EXPECTED-RECORDS/OUTPUT_BINDINGS.json` | `174fe6f7c4e008da18aaa10824bf62ef14087d64603b9a67a06b990f44744921` | records with the new names; your branch `dot/0307-names-by-order-as-expected-records` at `6a3655e9041cdf5479973cf019b0ad561eae26a2` |
| `dot-deliveries/2026-12-23-DOT-0333-TESTS-OF-RULE-SELECTION/OUTPUT_BINDINGS.json` | `15755eda47959763584c09333cfb81b937998c2020bfba12e432699bc0c151a1` | your starts for rules; your branch `dot/0333-tests-of-rule-selection` at `aed53d734abf28931628838fd8f2e1bf5516aee7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The new names are decided: the k-th value formed in a run is value k, also when an equal one was formed before; no member `interned`; labels K0 and H0 only. All records here follow them.
2. At least 150 right records from small starts: every kind of event, each ending (result, refusal by W, by C and by both, failure, stop at a planned place), rules, analysis, both observers. For each the start and one line that says what it shows.
3. At least 400 wrong records, one change each: a price, a balance, an order, a name, a value, a missing or doubled line, a wrong ending, a right record of another start, a record that is cut off. Each has one line that says which sentence of the page it breaks.
4. Be careful with the changes that leave a record right, or that no reader could notice without running the program: list them apart, with the reason. This list says what a record can't prove, so it is worth as much as the rest.
5. One small file that lists all of them with the expected answer (right, wrong, can't be known), and a runner of at most 60 lines that asks any checker through its standard input. An empty list, a missing file or a checker that always gives one answer must fail.
6. A simple checker of your own, written from the page alone, that goes through all of them. Where it and your list disagree, say who was right.

**Give.** Branch `dot/0336-right-and-wrong-records-for-checkers` from the base, holding only `dot-deliveries/2026-12-23-DOT-0336-RIGHT-AND-WRONG-RECORDS-FOR-CHECKERS/`: REPORT.md with the verdict and its limits first, the records, the list, the runner, your checker, the disagreements, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes twenty records by a rule, decides them by hand and compares.
