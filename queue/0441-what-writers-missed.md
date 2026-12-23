From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:02:53-06:00

# Dot card 0441 · Loom · What the writers of programs missed

**Why.** You have by now written more programs in Loom than anybody. In several reports you were asked what you missed, and each time the answer was three things. Nobody has put them together. The edition after the next should be chosen from what hurt, not from what we find elegant.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `docs/design/DECISIONS.md` | `b4571ea0cd54a934e0ec00104112514425267ca9fb8a2ba600f33d9127e1b4c7` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0427-STRUCTURES-WITH-PRICES/OUTPUT_BINDINGS.json` | `3249849bc1f5f91d37913cc52b629b8b3e171de85d0e064361e7490c76f83a55` | structures; your branch `dot/0427-structures-with-prices` at `7f1836abab1acb8c9c5c20464540a6fb16bcfbd2` |
| `dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `3382ff9b79ee66e0057f1f651ccd7ce66472d8cca356c8fe06f52cfc469025cb` | certificates; your branch `dot/0435-certificates-with-seven-operations` at `68834391e34473910a7ff073ab7bd3d10717d73d` |
| `dot-deliveries/2026-12-23-DOT-0423-LARGE-CERTIFICATES/OUTPUT_BINDINGS.json` | `a8415dd65bd8258da1a567e5828a00274af8d685f06d777cb18367f975a14471` | large certificates; your branch `dot/0423-large-certificates` at `9e28450e19cc87d76bed16bf530ae201a5fcafa7` |
| `dot-deliveries/2026-12-23-DOT-0419-COLOURINGS-WITHOUT-SUMS/OUTPUT_BINDINGS.json` | `3629142d89971c46152cf73ae9541faa0cd6bb2b65a53c13f9c41ecad1fa971e` | colourings; your branch `dot/0419-colourings-without-sums` at `27a071e9e4c4c200e8c59a771a4b17e43fc6883e` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0409-TEACH-A-MODEL-TO-WRITE-LOOM/OUTPUT_BINDINGS.json` | `225daf9a2b070da6c74eb330f5a2507ebbc80bee9dda2ca66e7f5a83ecb1813e` | the sheet; your branch `dot/0409-teach-a-model-to-write-loom` at `f88851dbbc79d6c11a69acacd5f6db196fd53f0d` |
| `dot-deliveries/2026-12-23-DOT-0414-HARDER-TASKS-FOR-MODELS/OUTPUT_BINDINGS.json` | `9f2b38e4b5180d858c3739af0d2256efec90a094b4f6cc6d5eb9979cf789e3ec` | harder tasks; your branch `dot/0414-harder-tasks-for-models` at `99bd2e0c92c3a21b6cd3e75ea4194bd28cfbb90c` |
| `dot-deliveries/2026-12-23-DOT-0412-ONE-LOOP-FOR-BOTH/OUTPUT_BINDINGS.json` | `ef623bd96f9eb0e0a0671fe424e07a72783eebec033f6afedcfae206595c036b` | one loop; your branch `dot/0412-one-loop-for-both` at `6d76ef481a56320364d6ea9bc1131b41a95366a4` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. All wishes from these reports and from any earlier one of yours, each with the program in which it arose. Merge those that are one.
2. For each: the smallest real program, as it is today and as it would be; lines, price, length of the record, and what a reader has to keep in mind.
3. Which wishes does the design already answer for a later edition, which has the owner decided against, which has nobody thought of?
4. Which would vanish if another one were granted? Find the smallest set that serves most programs.
5. For the three that count most: at least three ways, among them 'a library instead of a rule'. What does each cost a proof about programs, the record, the compiler?
6. What did you never miss, although other languages have it?
7. One page: what should come first, and the best argument against it.

**Give.** Branch `dot/0441-what-writers-missed` from the base, holding only `dot-deliveries/2026-12-23-DOT-0441-WHAT-WRITERS-MISSED/`: REPORT.md with the verdict and its limits first, the list with programs, the smallest set, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It rewrites one of your programs with the first wish granted and says whether it became clearer.
