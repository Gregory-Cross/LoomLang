From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:03:32-06:00

# Dot card 0452 · Loom · The size of an open call

**Why.** After the seven operations comes a limit on what is alive at one time (DESIGN.md, 'What is alive at one time'). The owner has decided that; one rule is open: how large is a call that is still open? That number decides at which moment a run stops, so it must be exact, the same for everybody, and readable from the text of a definition.

**Every file of the repository at the commit of this card is an input, and it is bound.** A Git commit names a tree, and the tree names each file by the digest of its content; whoever has the commit has every file's identity. So no file of that commit is ever 'unbound', although its SHA-256 doesn't stand in the table. The same holds for every file of a branch at a commit that this card names. If your rules want SHA-256 lines, make them yourself from the checked-out commit and seal them with your delivery. Apply the patches to your own copy; that copy is yours to change.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY/OUTPUT_BINDINGS.json` | `56cfb44a9223d1f4f74198c15886e983df29b4f412d48c4312e7b3a8b44901ee` | an evaluator from the text on live memory; your branch `dot/0344-an-evaluator-from-the-text-on-live-memory` at `06cf409ff61289eb59f84f37b25bf1b4c5ceb60b` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0434-A-STRETCH-REALLY-RUN-AGAIN/OUTPUT_BINDINGS.json` | `76a73499ed37177d60da82bc7603e9231ffdb3566531aa647cfc2dda186c8c45` | a stretch run again; your branch `dot/0434-a-stretch-really-run-again` at `a4462f6d8f0922670f1d115bed757d6a1b8e5372` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The proposal in DESIGN.md as a rule that two people apply in the same way: ten definitions, the number for each, with every step.
2. At least three other rules, among them the simplest (each open call counts one) and one that follows what a compiled program really needs. For each: the program with the largest gap between number and need.
3. A program that changes nothing but the order of two lets, or renames, or wraps an expression: does the number change? Should it?
4. Calls to itself in last place, calls inside arguments, analyses within analyses, definitions by rules: does each rule say something sensible?
5. Your evaluator with the limit, under two rules; 2,000 drawn programs: how often do they stop at different places?
6. Prove for your choice: the storage of a run is at most a constant times the limit, plus what doesn't depend on it. What is the constant?
7. One page for the owner: the question in plain words, the lean, what a no costs.

**Give.** Branch `dot/0452-the-size-of-an-open-call` from the base, holding only `dot-deliveries/2026-12-23-DOT-0452-THE-SIZE-OF-AN-OPEN-CALL/`: REPORT.md with the verdict and its limits first, the rule with ten examples, the comparison, the proof, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It computes the number for two definitions from your rule only.
