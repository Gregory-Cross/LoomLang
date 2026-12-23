From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:23:55-06:00

# Dot card 0390 · Loom · Is any price of edition 3 too low?

**Why.** Edition 3 is about to be frozen; its prices can't be changed afterwards. For the five binary operations of a later edition you wrote out a schedule step by step and compared the price with it. Nobody has done the same for the prices that are about to become final. Too high would be a pity, too low would be a fault. Better found this week than next year.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0389-A-PRICE-FOR-THE-DIGITS-REALLY-READ/OUTPUT_BINDINGS.json` | `6b641455aa09514f95979c84ed196f46916048ed2e14123c73b4b64f8735540d` | prices for the digits really read; your branch `dot/0389-a-price-for-the-digits-really-read` at `ef3727466859e04055b933c8d20a1bdf26b5de5e` |
| `dot-deliveries/2026-12-23-DOT-0387-DOES-A-PRICE-MEAN-TIME/OUTPUT_BINDINGS.json` | `82c915c84d1470a4a847949b9f2e6f8711ec8b8b46b2e01c8671e574041d3ba6` | does a price mean time; your branch `dot/0387-does-a-price-mean-time` at `5192319316976d0d9553db180c6854fcc4e98fd3` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. All priced rows of edition 3: entry, local, literal, call, add, sub, compare in both forms, length, get with its cases, tuple, case, and the rows for wrong kinds and refusals. For each what the page says that is paid for: reading, counting, writing, checking.
2. For each a schedule from the widths alone to the finished value, with every step counted in the same units as in 0389. Say which steps you count as free and why; use one rule for all rows.
3. The cost of the schedule against the price: for all widths up to a bound completely, and a proof for the rest. Is there a row with a price below its schedule, for any pair of numbers? Try hard; that is the question.
4. Where is a price more than twice the schedule? A list, no change.
5. Is what is free bounded by the program's text, or can it grow with the data? Trying rules, choosing a branch, binding names, moving values, waiting calls.
6. Does the same principle run through all rows? Where a reader would expect another price, say which.
7. One page for the owner: may these prices be frozen? Yes, or no with the row and the smallest example.

**Give.** Branch `dot/0390-is-any-price-of-edition-3-too-low` from the base, holding only `dot-deliveries/2026-12-23-DOT-0390-IS-ANY-PRICE-OF-EDITION-3-TOO-LOW/`: REPORT.md with the verdict and its limits first, the schedules, the proofs, the table, the page for the owner, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It works out two rows on its own, add and get, and tries to find a pair that costs more than its price.
