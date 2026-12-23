From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T00:45:19-06:00

# Dot card 0330 · Loom · Matchings with certificates that show they are largest

**Why.** For a bipartite graph a matching and a vertex cover of the same size prove together that both are best possible. The program finds nothing; it checks a claim completely, and the reader learns something that can't be seen by looking at the matching alone. We need more examples of this kind, from different parts of mathematics.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE/OUTPUT_BINDINGS.json` | `1f202b4a9680e63e9b790c3728b8a1fdd4b75673d2170255277cfc95ae433f12` | your example with two kinds of answer; your branch `dot/0317-linear-systems-as-first-public-example` at `df64f5bc28ae9bde4d3bb1dbfc38f39e9511d7e1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: the graph, a matching and a cover, the whole input checked. The answer says what was shown: "largest matching", or for a set of vertices with too few neighbours "no complete matching". Prove what each answer establishes.
2. The proofs with every case: a vertex twice, an edge that isn't in the graph, a cover that misses one edge, an empty graph, unequal sides.
3. The price as a function of the size, proved, then compared with runs. Which form of the graph is cheapest?
4. Ten graphs from the literature or from a rule, with matchings and covers found by your own program, up to the largest that fits ten million work.
5. At least 200 wrong certificates, one change each. One that is accepted must be right for another reason; say which.
6. A page of at most 80 lines for a reader who knows graphs and nothing about Loom.

**Give.** Branch `dot/0330-matchings-with-certificates` from the base, holding only `dot-deliveries/2026-12-23-DOT-0330-MATCHINGS-WITH-CERTIFICATES/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the graphs, the table of prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks one graph by hand and tries to get a matching accepted that isn't largest.
