From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:45:07-06:00

# Dot card 0425 · Loom · A record that needn't be kept whole

**Why.** Your four large objects showed what breaks first: not the arithmetic, not the document, but the volume of the record. A short form gives a factor of three or four; that only moves the wall. A run of a billion steps can't be written down at all. Yet its result should still be checkable by somebody who doesn't trust the runner.

An old idea: the runner publishes only a short digest at every thousandth step, chained or as a tree. A doubter picks some stretches at random, or the first one in dispute, and runs only those again. What of Loom's promise survives that?

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

This is a design with a trial, a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0423-LARGE-CERTIFICATES/OUTPUT_BINDINGS.json` | `a8415dd65bd8258da1a567e5828a00274af8d685f06d777cb18367f975a14471` | large certificates; your branch `dot/0423-large-certificates` at `9e28450e19cc87d76bed16bf530ae201a5fcafa7` |
| `dot-deliveries/2026-12-23-DOT-0411-A-SHORT-RECORD/OUTPUT_BINDINGS.json` | `ac8b525010e960a80f9ad5c323c58987cb7a3c16f4383ee09bcb55f9cd97b26f` | a short record; your branch `dot/0411-a-short-record` at `777520687ff25794011498934416ec8ba43542a5` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What must be known at the start of a stretch so that it can be run alone? Values alive, open calls, balances, the counters for names. How large is that for ten different programs, at every step? The largest and the typical.
2. A definition: digests of what, in which order, where in the record; how a stretch is asked for and answered; what a doubter does step by step. In one page, without a word that only specialists know.
3. What does a passed check of k stretches out of n say, exactly, about a dishonest runner, and what does it say about an honest one with a rare fault? No probability without its assumption.
4. Two parties disagree about one run: how do they find the first wrong step, and how much must each of them run and send?
5. A trial beside the evaluator, in Python on finished records of at least 100 MB (make them): write digests, throw the record away, answer questions, find a planted wrong step.
6. What must stay in the visible record in any case: the start, the answer, the price, the stop?
7. The best argument against: where does this give up something that the owner of the language cares about, exactness above all? What do existing systems with the same idea do, by general search terms, with their sources?
8. Your recommendation on one page.

**Give.** Branch `dot/0425-a-record-without-the-volume` from the base, holding only `dot-deliveries/2026-12-23-DOT-0425-A-RECORD-WITHOUT-THE-VOLUME/`: REPORT.md with the verdict and its limits first, the sizes, the definition, the trial, the exact statement of what a check says, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plays the doubter on a small run with the definition only.
