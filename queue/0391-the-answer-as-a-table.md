From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:23:59-06:00

# Dot card 0391 · Loom · An answer in which each part stands once

**Why.** You found it: a run that pays 7d + 2 can have an answer whose printed length doubles with every step, since shared parts are written again each time. For the next edition there is a proposal: write the answer as a table in which each different part stands once, as the input already does. Before it is decided, somebody should work it out and try to break it. It changes nothing in edition 3.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0387-DOES-A-PRICE-MEAN-TIME/OUTPUT_BINDINGS.json` | `82c915c84d1470a4a847949b9f2e6f8711ec8b8b46b2e01c8671e574041d3ba6` | does a price mean time; your branch `dot/0387-does-a-price-mean-time` at `5192319316976d0d9553db180c6854fcc4e98fd3` |
| `dot-deliveries/2026-12-22-DOT-0290-A-SHORT-RECORD/OUTPUT_BINDINGS.json` | `4adc501f8c1f5876760fb53493c074b21c38c36d494cc6779acf82a9515677cd` | a short record; your branch `dot/0290-a-short-record` at `2b00798f98df0880c3e0819ec1c331efca470639` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Define the table: which parts are "different", in which order do the rows stand, how does one row point at another? Two runs with equal answers must give the same bytes, however the answer was made. Prove it. What does "equal" cost to find out?
2. How long can the table be, against the price of the run and the size of the input? A proof, with the best constant that you find, and a family that reaches it.
3. How much work is it to make the table from the values in memory, without making the long form first? An algorithm with a bound; what does it do with 10,000 parts that are all alike, or all different?
4. Back again: from the table to the long form and to any one part, and a check that a table is well formed. What must a reader refuse?
5. The same question for the rest of the record: evidence of get, operands of waiting calls. You found one more place that grows with the square; where else?
6. What is lost? Small answers are easier to read in full. Write ten answers in both forms and let two private readers use them.
7. A text of at most 30 lines for an edition's page, and a reference program of at most 150 lines.

**Give.** Branch `dot/0391-the-answer-as-a-table` from the base, holding only `dot-deliveries/2026-12-23-DOT-0391-THE-ANSWER-AS-A-TABLE/`: REPORT.md with the verdict and its limits first, the definition, the proofs, the algorithm, the comparisons, the text, the program, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It makes the table for three values by hand and tries to find two equal values with different tables.
