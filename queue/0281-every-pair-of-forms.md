From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:41:44-06:00

# Dot card 0281 · Loom · Every pair of forms: the smallest program for each

**Why.** A test fault survived for weeks because no program ever let the subject of a choice come to the same choice a second time. Random programs rarely make such pairs. A complete table would.

**Goal.** For each ordered pair (outer form, inner form, place) of edition 3 that the pages allow, one smallest program with its frozen answer.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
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
| `dot-deliveries/2026-12-22-DOT-0269-FIFTY-PROGRAMS-WITH-ANSWERS/HANDOFF.md` | `519965dbaf7fee23d4f828641023cfea2fbd91e3a08b4cbcdfa7b9160567fc32` | the form of your earlier packet; your branch `dot/0269-fifty-programs-with-answers` at `87c5d219a2db7622c736fa78cb32e5fc23f44c7f` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The list of forms and of places in each form, from the pages. Then the table of pairs: allowed, or impossible with the sentence that forbids it. Count both.
2. Triples only where a value or an owner passes through the middle form: a choice inside a subject of a choice, a let inside an argument, a call in last position inside an arm inside a let, and the like. Give the rule by which you chose them.
3. The same site reached twice: for each form that can be, a program where the second visit happens while the first is still open, and one where it happens after.
4. For each program a complete start document, the expected ending, result and both prices, and the count of paid events by kind.
5. Each program a second time with one unit of work too little and one unit of construction too little.
6. Two models by different methods; they must agree on every line before you freeze.
7. All documents in one file, one per line, with a stable name for each; the table points to the names.

**Give.** Branch `dot/0281-every-pair-of-forms` from the base, holding only `dot-deliveries/2026-12-22-DOT-0281-EVERY-PAIR-OF-FORMS/`: REPORT.md with the verdict and its limits first, the table, the documents, the answers, both models, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs all documents on the reference evaluator and on compiled programs.
