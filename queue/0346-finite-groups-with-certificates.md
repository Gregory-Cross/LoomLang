From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:03:17-06:00

# Dot card 0346 · Loom · Finite groups: tables, maps and two kinds of answer

**Why.** Two tables of the same size: do they show the same group? A map between them proves yes; a number that differs, such as the count of elements of an order, proves no. The program finds nothing and checks everything. It is an example from algebra, which we don't have yet.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0330-MATCHINGS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `cb562c33687e153121dc656cfb98f6738564502a941c1c0da6b8208398a2d8b7` | your example with two kinds of answer; your branch `dot/0330-matchings-with-certificates` at `cf62eb9f18da2a1f7b7fe9d9e73ed9ca6cb99648` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: a table with everything checked that makes it a group, a map that is claimed to be an isomorphism, and a certificate for "not isomorphic" by counts. The answer says which of the two was shown.
2. The proofs, complete: is associativity checked for all triples, or from generators (Light's test), and why is that enough? What does the certificate for "no" prove, and for which pairs of groups does no such certificate exist?
3. The price as a function of the order, for both ways of checking associativity, proved and compared with runs.
4. All groups up to order 12, each pair of the same order. The smallest pair that your "no" certificates can't tell apart: what would be needed?
5. At least 200 wrong certificates or tables, one change each, among them tables that are quasigroups or loops but no groups.
6. A page of at most 90 lines for a reader who knows what a group is.

**Give.** Branch `dot/0346-finite-groups-with-certificates` from the base, holding only `dot-deliveries/2026-12-23-DOT-0346-FINITE-GROUPS-WITH-CERTIFICATES/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the groups, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks one table by hand and tries to get a table accepted that is no group.
