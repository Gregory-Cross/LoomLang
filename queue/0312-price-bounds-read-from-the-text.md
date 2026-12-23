From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T22:39:53-06:00

# Dot card 0312 · Loom · Bounds on the price of a program, read from its text

**Why.** A run of Loom tells its exact price afterwards. Before the run nobody can say more than "try it with an allowance". For many programs the text alone gives a bound, and a bound with a proof would let a user choose an allowance and a compiler plan memory.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `feefe95b36d9004145eb0fa0bf2057ff9417573e`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `fe06e7fe3090f32df443266b1cc187b2a224127dbc62f1ef664cbb8e615fe348` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0299-RANDOM-PROGRAMS-OF-EDITION-3/OUTPUT_BINDINGS.json` | `94665abc477a5469781fbcd3ccfd3604d979899334baba853db63fa5cf9699ce` | your generator of programs; your branch `dot/0299-random-programs-of-edition-3` at `6b99ff483a1d9f577e71c6a382485699158ca578` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Definitions: for a definition with given widths of its arguments, an upper and a lower bound of work, construction, number of events and width of the result. Say exactly for which starts a bound must hold, also for runs that fail or have no matching rule.
2. Programs without a call of themselves, directly or by way of others: rules that compute the bounds from the text, one for each form of edition 3. Prove for each that it is sound. How do branches, rules that don't fit and shared operands enter?
3. Programs that call themselves: a certificate that the author of a program supplies, such as a natural number that falls with each call and a bound for each call. State what a small checker must verify, prove that this is enough, and give three examples: a loop over a list, a doubling, a nested loop. When is there no such certificate?
4. Write the calculator and the checker (Python, no library). Freeze predictions, then run at least 3,000 random programs of your generator and 100 written by hand: every price within its bounds, no exception. Count how often the bound is exact, and how large the ratio gets otherwise; the smallest program for each cause of slack.
5. Plant at least 20 faults in the rules and see that the runs notice them. A fault that only makes a bound larger needs another test; say which.
6. What would have to change for the coming operations multiply, divide and shift?

**Give.** Branch `dot/0312-price-bounds-read-from-the-text` from the base, holding only `dot-deliveries/2026-12-22-DOT-0312-PRICE-BOUNDS-READ-FROM-THE-TEXT/`: REPORT.md with the verdict and its limits first, the rules with proofs, the calculator, the checker, the table of runs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It tries to break five rules with programs of its own and checks one certificate by hand.
