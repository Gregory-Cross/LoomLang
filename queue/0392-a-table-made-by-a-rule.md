From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:24:03-06:00

# Dot card 0392 · Loom · All squares below n: a row made by a rule

**Why.** In edition 3 the number of entries of a tuple is fixed by the program's text. All 75 tuples that you wrote in your checkers and library have two or three entries; every longer one came from outside. So a checker of matrices has to be handed the product instead of computing it. A designer proposes a form `table i < n of e`: the row whose entry at i is e. Not decided, and not before the edition after next.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0373-YOUR-PROGRAMS-WITH-REAL-MULTIPLICATION/OUTPUT_BINDINGS.json` | `c482d512341b731184ae65f74c491b65ccc2ba4c083395a9f6c4cb3d5be86c89` | your programs with real multiplication; your branch `dot/0373-your-programs-with-real-multiplication` at `5081503ed05a89a7ef9a510704a180b83aae1bb1` |
| `dot-deliveries/2026-12-23-DOT-0365-WHAT-THE-LANGUAGE-MADE-YOU-DO/OUTPUT_BINDINGS.json` | `8d06209fcbbbc7228e187b04aa44acef6e8c62bffe2510770015732ff24d990c` | what the language made you do; your branch `dot/0365-what-the-language-made-you-do` at `842dfd57aca4d57c08b96f5687d41579742ba0a3` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does DESIGN.md say about sequences and loops? Quote. Which other ways are there to get a row whose length is known only in the run? At least four, among them joining two rows and filling one step by step, each in five lines with its price.
2. The meaning of `table` exactly: when is n read, may e call and refuse, what is alive meanwhile, what if n is 0 or enormous, where can a run stop, and what does the record show at each step?
3. A price from a schedule, with the entries and the room for the row. When must the room be paid, before or after? Is it ever too low?
4. An evaluator of your own, small, for edition 3 with this form and with your second-best way.
5. Six programs in three ways, with chains of pairs, with your second-best form and with `table`: squares, product of two matrices, sum of two polynomials, a sieve, reversing, sorting with evidence. Prices and lengths.
6. What can't be said well even with `table`? Which of these need a loop that carries a value along?
7. Two pages for the designers, with the best argument against the form.

**Give.** Branch `dot/0392-a-table-made-by-a-rule` from the base, holding only `dot-deliveries/2026-12-23-DOT-0392-A-TABLE-MADE-BY-A-RULE/`: REPORT.md with the verdict and its limits first, the quotations, the meaning, the price, the evaluator, the programs, the two pages, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes one of the six in its own favourite form and compares prices.
