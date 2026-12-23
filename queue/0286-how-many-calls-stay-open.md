From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:41:50-06:00

# Dot card 0286 · Loom · How many calls stay open: a bound from the text

**Why.** A compiled program stops after 64 open calls. Many right programs need more, and today one finds out only by running them. A bound worked out from the text would tell the author before the run, and later the limit could be set for each program.

**Goal.** A method that computes from the program's text a true upper bound for the number of open calls, or says that it can't.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `compiler/m2/machine/calls.py` | `a7644d7b67f5e465871c78f373e9e77b3d9fa53f048baa3493ebef032ab83cb2` | LoomLang at the base |
| `compiler/m2/machine/a1_emit.py` | `dd35bf810b56b69e2a2e4fdf40876cee9851286389a6000998a8b8c9cc73f5b0` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0277-SORTING-WITH-PROOF/PRICE.md` | `fa0cc8ad5e74cfa3a5144f4fc0eeab68118bd99e97925dc6b740e6a06fba845e` | your sorting programs with their depths; your branch `dot/0277-sorting-with-proof` at `2f326b1bf4d88c6826f7ab736b40ca7ead97fc3f` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Which calls keep a frame open and which don't, from the pages and from the two source files. Do these agree in every place?
2. The simple case: no definition reaches itself except by calls in last position. Prove that the longest path in the graph of calls is the exact answer or say when it isn't.
3. Calls that come back to the same definition: three patterns where a bound follows, such as a number that falls by one, a part of a value, a list that gets shorter. What must be checked in the text for each? Prove the bound.
4. The answer as data: the bound as a formula in the inputs, with the evidence, so that a small checker can confirm it without repeating the search.
5. Try it on ten programs of your earlier deliveries: bound, true depth from your model, and where the method says that it can't.
6. Two programs that would fool a careless version.
7. What should the compiler do with the bound? Three answers, with cost now and later.

**Give.** Branch `dot/0286-how-many-calls-stay-open` from the base, holding only `dot-deliveries/2026-12-22-DOT-0286-HOW-MANY-CALLS-STAY-OPEN/`: REPORT.md with the verdict and its limits first, the method, the proofs, the checker, the table of ten programs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It tries to fool the checker and compares the depths with compiled programs.
