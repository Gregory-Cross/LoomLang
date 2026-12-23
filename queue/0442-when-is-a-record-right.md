From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:23:29-06:00

# Dot card 0442 · Loom · When is a record right? A list of rules for a checker

**Why.** Two newcomers read our pages, and both said at the same point that they would stop: 'You say that others can check the record. Where is the program?' Somebody is writing one. Before it can be judged, one must know what it has to check, and prove that this is enough.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0434-A-STRETCH-REALLY-RUN-AGAIN/OUTPUT_BINDINGS.json` | `76a73499ed37177d60da82bc7603e9231ffdb3566531aa647cfc2dda186c8c45` | a stretch run again; your branch `dot/0434-a-stretch-really-run-again` at `a4462f6d8f0922670f1d115bed757d6a1b8e5372` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The rules: a numbered list, each about one line or two neighbouring ones of a record together with the start, so that a record that keeps all of them is the record of the run. From the page alone. Each with the sentences of the page behind it.
2. A proof on paper that the list is enough: any text that passes equals the run's, byte for byte. Which rules look at a line far back, and what must a checker remember for them?
3. Is each rule needed? For each a wrong record that breaks only this one.
4. What can a checker do that sees only the record and not the start? What is the largest promise that is then true? A checker that saw only every hundredth line?
5. The checker itself, written from your list and not from your evaluator, small. Your 2,000 records and the 640 of the set pass. 5,000 with one change each, of every kind of member, are refused: which rule refuses which?
6. How much cheaper than the run is the check, in memory and in time, for ten large records? If it isn't cheaper, what is it good for? One honest paragraph.
7. The list as one page for somebody who will write a checker in another language.

**Give.** Branch `dot/0442-when-is-a-record-right` from the base, holding only `dot-deliveries/2026-12-23-DOT-0442-WHEN-IS-A-RECORD-RIGHT/`: REPORT.md with the verdict and its limits first, the list, the proof, the wrong records, the checker, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes a wrong record that looks right and sees whether a rule catches it.
