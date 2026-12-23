From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:18:24-06:00

# Dot card 0280 · Loom · The greatest common divisor with its evidence

**Why.** The greatest common divisor with its two coefficients is the smallest example of a result that carries its own proof: whoever has the coefficients can check it by two multiplications and an addition.

**Goal.** One program that returns divisor and coefficients, one that checks them, both proved, with prices that show what evidence saves.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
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
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0265-HOW-TO-PROVE-A-PROGRAM/REPORT.md` | `47b2ab975ec66feb11de0dce91d7daac063f356eb9fc53e50d4c8c7699f04810` | your rules for proofs about programs; your branch `dot/0265-how-to-prove-a-program` at `c4e08b7a18ccc9d20063e126e0cc2d0748b28e1d` |
| `dot-deliveries/2026-12-22-DOT-0260-INTEGERS-WITH-A-SIGN/REPORT.md` | `ff62dbf796f0d337deefe59b6e99ba035fd19f194d20cb312f8b42613938a257` | your constructions of numbers with a sign; your branch `dot/0260-integers-with-a-sign` at `215c78f160533fabd2a12a892bfc7c5932b2d6a1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The mathematics with proofs: why a common divisor that is a combination is the greatest; bounds for the size of the coefficients.
2. The program in edition 3 by repeated subtraction, with natural numbers only: how are the signs of the coefficients held without negative numbers? Then a form with division with remainder, marked as outside edition 3.
3. The checker, as small as possible, in edition 3.
4. Proofs of all three from their texts.
5. Prices as formulas in the numbers and their widths; worst cases, among them neighbouring Fibonacci numbers.
6. For which inputs is checking cheaper than computing, and by how much?
7. Start documents, and runs for all pairs up to 60 and for fifty pairs with up to 200 bits in the second form.

**Give.** Branch `dot/0280-common-divisor-with-evidence` from the base, holding only `dot-deliveries/2026-12-22-DOT-0280-COMMON-DIVISOR-WITH-EVIDENCE/`: REPORT.md with the verdict and its limits first, the proofs, the three programs, the formulas, the answer to point 6, the start documents, the runs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs the documents and recomputes the formulas.
