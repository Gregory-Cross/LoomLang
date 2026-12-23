From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:44:20-06:00

# Dot card 0459 · Loom · The limit on what is alive, in an evaluator and on a page

**Why.** The owner has decided that a limit on what is alive at one time comes in a later edition. The definition in DESIGN.md (15.13) and your rule for an open call are proposals. Before anybody builds them we want to see them as a page that two people apply in the same way.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0452-THE-SIZE-OF-AN-OPEN-CALL/OUTPUT_BINDINGS.json` | `19e62cf203032f2e170daa8c008a205361dd483aa0ed600a5ab323f6a3f17451` | the size of an open call; your branch `dot/0452-the-size-of-an-open-call` at `44879cacac19d645769efb37c2bb21b76a42b120` |
| `dot-deliveries/2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY/OUTPUT_BINDINGS.json` | `56cfb44a9223d1f4f74198c15886e983df29b4f412d48c4312e7b3a8b44901ee` | an evaluator from the text on live memory; your branch `dot/0344-an-evaluator-from-the-text-on-live-memory` at `06cf409ff61289eb59f84f37b25bf1b4c5ceb60b` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The rule as page text in the manner of EDITION.md: owners, when each lets go, the size of an open call, the check before an event, what a stop for this reason writes, and in which order it stands with the two limits that exist. Every sentence needed, none twice.
2. Twelve small examples, each with the number after every step, worked by hand.
3. Your evaluator with the limit. The same programs without a limit give the same answers, prices and names as before.
4. A second evaluator, written by somebody who sees only your page: 2,000 drawn programs, 200 of them with rules and calls in last place. Every difference is a fault of the page: repair it, and say what was unclear.
5. Is the greatest number that a run reaches independent of the grants, as the price is? If a program is run again with exactly that number, does it end; with one less, does it stop? Prove or refute.
6. Two programs for the same task, one that holds much and one that holds little: does the number say what a writer would expect?
7. What remains for the owner: at most three questions, each with a lean and its price.

**Give.** Branch `dot/0459-living-memory-in-an-evaluator` from the base, holding only `dot-deliveries/2026-12-23-DOT-0459-LIVING-MEMORY-IN-AN-EVALUATOR/`: REPORT.md with the verdict and its limits first, the page, the examples, both evaluators, the differences, the questions, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It is the second author of step 4 and sees the page only.
