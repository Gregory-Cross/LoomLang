From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:43:06-06:00

# Dot card 0396 · Loom · A loop that carries a value along

**Why.** You have just worked out what a row made by a rule would bring. Its companion is the loop that carries a value from one turn to the next: sums, products, searching, Euclid. Today a definition calls itself in last place for that. Is a form of its own worth it, or is the self call enough? Not decided, and not before the edition after next.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0392-A-TABLE-MADE-BY-A-RULE/OUTPUT_BINDINGS.json` | `e300782daede73fa2cb40e78c86faa7e8f21ae5426972b2754b387c47adb54ea` | a table made by a rule; your branch `dot/0392-a-table-made-by-a-rule` at `8659b34912c28d47295d27a4cc6b700c44120c0c` |
| `dot-deliveries/2026-12-23-DOT-0380-TAKING-TURNS-WITHOUT-GROWING/OUTPUT_BINDINGS.json` | `5a1fc8e7cd89ed6b43a3f96aa58638350e8c132ae5e78e74ca9a38f1a485fe6d` | calls that take turns; your branch `dot/0380-taking-turns-without-growing` at `29e6fda6ad9d1766b7804d3fd468c0e92936abf7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does DESIGN.md already say about loops, their prices and their bounds? Quote with sections. What did you use in your programs, and how often?
2. Three candidates in five lines each, among them the self call as it is and a loop with a count known beforehand. For each: what is paid when, what is alive, where can it stop, what does the record show at each turn?
3. A loop with a count always ends. What can one prove with it that one can't with a self call? What can't be written with it?
4. An evaluator of your own for the candidates; six programs in all of them: sum, power, Euclid, a search that ends early, two values carried along, a loop in a loop.
5. Prices, lengths, and the price bound that a reader can work out without running anything.
6. Together with the row by a rule: is there one form that is both? Find it, or show why not.
7. Two pages for the designers, with the best argument for changing nothing.

**Give.** Branch `dot/0396-a-loop-that-carries-a-value` from the base, holding only `dot-deliveries/2026-12-23-DOT-0396-A-LOOP-THAT-CARRIES-A-VALUE/`: REPORT.md with the verdict and its limits first, the quotations, the candidates, the evaluator, the programs, the two pages, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes Euclid in each candidate and bounds its price by hand.
