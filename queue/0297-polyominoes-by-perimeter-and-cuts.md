From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:40:48-06:00

# Dot card 0297 · Loom · Polyominoes by perimeter and cut squares: one finished program

**Why.** A reviewer has gone through your six questions. Trees, partitions and points in a plane have quick methods; polyominoes, counted by perimeter and by the squares whose removal disconnects them, are the best candidate left for a first real question to a compiled Loom program.

**Goal.** One program of edition 3 for this count that goes as far as possible, with everything needed to believe its answer.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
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
| `dot-deliveries/2026-12-22-DOT-0227-QUESTIONS-WITHOUT-A-FORMULA/REPORT.md` | `ead8e5a9a71cfa166191a3d8c0ec15a77762b996fbe084dcd67b5ed6a84ee463` | your question Y and its tables; your branch `dot/0227-questions-without-a-formula` at `71bbdec6afef74da47f736d8ad8ce100ea0d90b3` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Search the literature: is the joint count known, for which sizes, by which method? Give titles, authors, years and links; say what you couldn't open. If the table is already known up to size 16 or more, say so first: that decides whether the rest is worth doing.
2. A gate before any program: does either statistic add up over parts, or does a symmetry group move most cases onto a few, so that a method without listing exists? Give the attempt, not only the verdict.
3. The method: each shape exactly once, up to translation, with a proof; how cut squares are found, with a proof.
4. The program in edition 3: only the forms of the edition, loops by a call in the last place, at most 64 open calls.
5. Totals to compare with: 760, 2,725, 9,910, 36,446 and 135,268 shapes for sizes 7 to 11. Your tables for sizes up to 9 from two different methods.
6. Exact work and construction for sizes 1 to 6 from your model, and an estimate, marked as one, for 7 to 14. Which size fits into a day of running, if a paid event takes about a microsecond?
7. What a stranger can check of the final table without repeating the search.

**Give.** Branch `dot/0297-polyominoes-by-perimeter-and-cuts` from the base, holding only `dot-deliveries/2026-12-22-DOT-0297-POLYOMINOES-BY-PERIMETER-AND-CUTS/`: REPORT.md with the verdict and its limits first, the literature, the gate, the proofs, the start documents, the tables, the prices, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs the small sizes on the reference evaluator and tries to find a quick method.
