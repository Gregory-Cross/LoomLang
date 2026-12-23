From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:23:27-06:00

# Dot card 0372 · Loom · Who wins this game? A strategy as evidence

**Why.** In a finite game without chance one of the two players can force a win, or both a draw. A strategy is evidence that anybody can check, and it is far smaller than the whole game: for the winner one move in each position, for the loser all of them.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0359-CAN-A-GRAPH-BE-DRAWN-FLAT/OUTPUT_BINDINGS.json` | `9128062cf6f70a892f10a5ed0faa2d4ca76e734d0c69fad8dfc1c300da637f0b` | your graphs with two kinds of answer; your branch `dot/0359-can-a-graph-be-drawn-flat` at `2f8006d2cb1169e3a7845f3ef6d747999d444eb6` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3 for games on a finite graph of positions: the positions, the moves, who is to move, the end positions, and for a claimed player the strategy. The whole input is checked. Games that can go on for ever are allowed: what is the evidence then that the winner really arrives? A number for each position that falls. Prove that this is enough.
2. Three kinds of answer: the first wins, the second wins, neither can force it. What evidence has the third?
3. The proofs with every case: a position without a move, a start that is already an end, a cycle.
4. The price as a function of positions and moves, proved as a bound, then compared with runs.
5. Eight games, among them Nim with small heaps, tic-tac-toe and a game with cycles, up to the largest that fits ten million work.
6. At least 200 wrong certificates, at least half of them for claims that are false.
7. A page of at most 80 lines, with one game that a child knows.

**Give.** Branch `dot/0372-who-wins-with-evidence` from the base, holding only `dot-deliveries/2026-12-23-DOT-0372-WHO-WINS-WITH-EVIDENCE/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the games, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plays one game against the strategy and tries to get a false winner accepted.
