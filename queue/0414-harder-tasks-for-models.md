From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:44:05-06:00

# Dot card 0414 · Loom · Where the sheet for language models breaks

**Why.** With your sheet of two pages, readers solved 60 of 60 tasks. That is remarkable, and it means that the tasks were too easy to tell us anything about the language. Now find the edge.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0409-TEACH-A-MODEL-TO-WRITE-LOOM/OUTPUT_BINDINGS.json` | `225daf9a2b070da6c74eb330f5a2507ebbc80bee9dda2ca66e7f5a83ecb1813e` | the sheet and its tasks; your branch `dot/0409-teach-a-model-to-write-loom` at `f88851dbbc79d6c11a69acacd5f6db196fd53f0d` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Twelve hard tasks, tests written first, among them: a checker that must refuse a false certificate; a search that needs a good order to stay within its price; two functions that call each other; a structure with invariants, such as a balanced tree; a program that must stay under a given price; and a task whose natural solution in Python uses a changing array.
2. Fresh readers, only the sheet. At least three for each task, among them, if you can, models of different strength. Count: refused, wrong, too dear, right; and how many tries.
3. The wrong ones, one by one: what did they believe about the language? Group them. That list is the most valuable part.
4. Shorten the sheet to one page. What breaks first?
5. For the three commonest mistakes: could the language, the notation or a message of the evaluator prevent them? For each a proposal and its best counter-argument.
6. Is a program written this way easy to check for a person? Take three, and let a reader say what they do.

**Give.** Branch `dot/0414-harder-tasks-for-models` from the base, holding only `dot-deliveries/2026-12-23-DOT-0414-HARDER-TASKS-FOR-MODELS/`: REPORT.md with the verdict and its limits first, the tasks, the counts, the groups of mistakes, the page, the proposals, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes one task and the short sheet and writes the program.
