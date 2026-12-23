From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:19:45-06:00

# Dot card 0294 · Loom · Whole records, written from the pages alone

**Why.** Our evaluator and our compiled programs agree byte for byte, but for about 270 members of a record nobody has ever written down what the pages demand: the parts of a price, the reads of digits, headers, holds, publication, the names of producers in pending work. If both sides share a mistake there, no test would show it. This card isn't like the others: accuracy counts, not the number of starts. Take all the time you need.

**Goal.** Twelve starts with their complete records, every line and every member, each value traced to its sentence.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/GET.md` | `e094f3ac4d444087d3ece65a6aba8f63082fb040a732360b3b45109fe018bb35` | LoomLang at the base |
| `docs/spec/evaluator/LENGTH.md` | `ce0cd437f6846db3ef4988d87f531c8f7b9895190f17b1b0c7609c8d802648d2` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `docs/spec/evaluator/MATCH.md` | `d5662dc949639079f631f466d3e6c00e6bbb893b61764f573a61aaac7a7934d8` | LoomLang at the base |
| `docs/spec/evaluator/UNMATCHED.md` | `20c6024575789c2946c514b8dd80c41e27665450b905702b08639b2f21b150ca` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/RESULT.md` | `a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605` | LoomLang at the base |
| `docs/spec/evaluator/OUTCOME.md` | `04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0281-EVERY-PAIR-OF-FORMS/REPORT.md` | `f5f006a2e0b3b57813f088fd9c7fe22eb852ef6a3125df218d269d959fa7fec1` | your smallest programs; your branch `dot/0281-every-pair-of-forms` at `eec72cfa7dc54a2f9da53c454a2938ebc2e05cd0` |
| `dot-deliveries/2026-12-22-DOT-0282-STARTS-FOR-RULES/REPORT.md` | `4cd7e590b7033edf09126877cbb682d82ab06c6e7bce8c699ffd3811769e99b0` | your starts for rules; your branch `dot/0282-starts-for-rules` at `b0c7f30fd5433e1006d250c9bb8a565326c93f1e` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The list of all lines that a record of edition 3 can have, and for each its members in order, from the pages and the descriptor. Where the pages don't fix a member or its form, say so: that list is a result of its own.
2. Choose twelve starts so that together they contain every line and every member that can occur: numbers of different width, tuples, tags, a choice taken and one not taken, a call by rule, a call without a match, a loop, a let, get inside and outside, a refusal by work and one by construction in each phase, a value formed again. Say how you know that nothing is missing.
3. Write each record out in full as JSON lines, as the pages demand them.
4. For each kind of member the sentence from which its value follows. For the reads of digits and the parts of the price, the calculation.
5. A second, separate derivation for each record; compare member by member; list every difference that you found and how it was decided.
6. Values are named as the present pages say. Mark each member that would change if the k-th value formed were simply called value k.
7. Don't look at the source of the evaluator and don't guess its behaviour: where the pages are silent, write OPEN in that place.

**Give.** Branch `dot/0294-whole-records-from-the-pages` from the base, holding only `dot-deliveries/2026-12-22-DOT-0294-WHOLE-RECORDS-FROM-THE-PAGES/`: REPORT.md with the verdict and its limits first, the list of lines and members, the twelve documents, the twelve records, the sentences, the open members, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It compares each record byte for byte with the evaluator. Every difference is examined, and OPEN places become sentences in the pages.
