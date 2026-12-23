From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:03:27-06:00

# Dot card 0451 · Loom · Whom does 'else' serve?

**Why, and please first.** An analysis over a choice may have an else. In edition 3 it serves the branches that are missing for this choice; a value of another kind, a number for instance, gives none and skips the else. The other rule would let else take everything. DESIGN.md (section 16.3) says that the question returns to the owner before the design closes, and asks for a checker or parser with mixed inputs to compare the two. Nobody has written it. Three out of three models that learned the language from one sheet believed the other rule.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `docs/design/DECISIONS.md` | `b4571ea0cd54a934e0ec00104112514425267ca9fb8a2ba600f33d9127e1b4c7` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0427-STRUCTURES-WITH-PRICES/OUTPUT_BINDINGS.json` | `3249849bc1f5f91d37913cc52b629b8b3e171de85d0e064361e7490c76f83a55` | structures; your branch `dot/0427-structures-with-prices` at `7f1836abab1acb8c9c5c20464540a6fb16bcfbd2` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Two real programs with mixed inputs: a checker for a certificate that may come in any shape, and a small reader of nested data. Each under both rules: lines, price, what a wrong input does.
2. Under today's rule: how does one write 'everything else'? The shortest honest way, its price, and how often one forgets it. Under the other rule: how does one notice that a number arrived where a case was expected?
3. A mistake that each rule hides: the smallest program in which a wrong value slips through unseen, for each.
4. What each rule means for proofs about programs, for checks before a run, and for definitions by rules, whose patterns must agree with it.
5. A third way at least, among them two different words.
6. Your lean, and the best argument against it.
7. One page for the owner, 20 lines, plain words. Edition 3 is about to be frozen with today's rule; a later edition may take the other. Is there a reason not to freeze it so? Say it in the first line.

**Give.** Branch `dot/0451-whom-does-else-serve` from the base, holding only `dot-deliveries/2026-12-23-DOT-0451-WHOM-DOES-ELSE-SERVE/`: REPORT.md with the verdict and its limits first, the programs under both rules, the two hidden mistakes, the page for the owner, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the owner's page only and decides; then it hears the best argument against and says whether it changes its mind.
