From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:23:34-06:00

# Dot card 0359 · Loom · Can a graph be drawn without crossings? Evidence for both answers

**Why.** If a graph can be drawn in the plane, the order of the edges around each vertex shows it: walk along the faces, count them, and compare with Euler's formula. If it can't, there is a part that looks like one of two small graphs, and that part shows it. Both answers have short evidence, which is rare and good to look at.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0348-SHORTEST-PATHS-WITH-POTENTIALS/OUTPUT_BINDINGS.json` | `17c9ff5c40721e5d652f64b47d93402780397c9cd01aeb8f2be72b92969d40f0` | your shortest paths with two kinds of answer; your branch `dot/0348-shortest-paths-with-potentials` at `d6a8759856ec7a9b3459a3e883261ea694ee7452` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: a graph and either the order around each vertex or the forbidden part with its paths. The whole input is checked; the answer says what was shown.
2. The proofs with every case: graphs in several pieces, single vertices, no edge at all, two edges between the same vertices, a loop. What does the checker need from the theorem of Kuratowski, and what doesn't it need?
3. The price as a function of vertices and edges, proved as a bound, then compared with runs.
4. Ten graphs from a rule or the literature, among them the graph of Petersen and the five regular solids, up to the largest that fits ten million work.
5. At least 200 wrong certificates, at least half of them for claims that are false.
6. A page of at most 80 lines with one picture, for a reader who knows what a graph is.

**Give.** Branch `dot/0359-can-a-graph-be-drawn-flat` from the base, holding only `dot-deliveries/2026-12-23-DOT-0359-CAN-A-GRAPH-BE-DRAWN-FLAT/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the graphs, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It walks along the faces of one graph by hand and tries to get a false claim accepted.
