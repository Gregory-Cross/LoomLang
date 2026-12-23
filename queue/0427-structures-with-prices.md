From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:45:15-06:00

# Dot card 0427 · Loom · Queues, heaps and maps, each with its price

**Why.** There is a library of numbers. Whoever writes a real program next needs containers: a queue, a heap, a map from numbers to values, a set. In a language without changing memory, each is a small piece of mathematics, with an invariant that can be stated and a price that can be proved.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `177af20b0aeebd8a27a4d2d39e11bfd81d75e73cb881423043c8684576354da6` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0393-SEVEN-RESULTS-PUT-RIGHT/OUTPUT_BINDINGS.json` | `2fd24de6b27945ea0b33b54be02f302c5440f571583ab3f9082ca38575d00642` | seven corrected results; your branch `dot/0393-seven-results-put-right` at `d1f34a223209b1221c8305e3dc67dab50c4b7d18` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Four structures, the simplest known form that has a good bound: a queue, a heap, a map with order, a set of numbers. For each the invariant in one line, and why each operation keeps it.
2. Programs in edition 3 with rules where rules read better than branches. A stranger must be able to follow them with the page beside.
3. A checker for each invariant, itself in edition 3, so that a structure from outside can be tested.
4. The price of each operation: exact where it is exact, otherwise a bound with proof, as a function of the number of entries and the length of the numbers. Beside it the measured ones for sizes 1 to 1,000.
5. At least 2,000 drawn sequences of operations against Python.
6. Two small programs that use them: shortest paths with a heap; counting equal entries with a map. Compared with the plain way on chains: from which size on does it pay?
7. What did you miss in the language? At most three things, each with the smallest program that shows it.

**Give.** Branch `dot/0427-structures-with-prices` from the base, holding only `dot-deliveries/2026-12-23-DOT-0427-STRUCTURES-WITH-PRICES/`: REPORT.md with the verdict and its limits first, the programs, the invariants with proofs, the prices, the comparison, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It performs three operations on a small heap by hand along your program.
