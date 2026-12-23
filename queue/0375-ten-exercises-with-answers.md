From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:43:56-06:00

# Dot card 0375 · Loom · Ten exercises, from the first number to a checker of your own

**Why.** The new pages bring a visitor to a first program of their own. Nothing leads on from there. Ten exercises, each with one new idea, would bring somebody who can already program to the point where they write a small checker with a proof on paper, which is what the language is for.

Also inputs, from the branch `claude/cloud-2026-12-23-pages-for-newcomers` at commit `dafa665b82c3c08d9456db8734aed7fe509691dd`:
- `cloud-deliveries/2026-12-23-pages-for-newcomers/REPORT.md`, SHA-256 `510bbf77833a5d0b5fd954e3dcc448495419de7147952ab15a3d34e238bb9bf1`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/README.md`, SHA-256 `47d44d6ff999c575c6e1dfe6d3b218bb8e8556305a3e2338ec8b010125edf098`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/MESSAGES.md`, SHA-256 `1dec093beb12da8730587a2a7fc2dd5e2d775d419c9435797e595b3f33e1370b`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RECORD.md`, SHA-256 `33421206a34ed9b2222a02d8431da09bb1dad14c43ac1f1d4d3a8f184c0d5202`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RUN.md`, SHA-256 `98b7e40ba8a020e54346c8e30569c2cdbb927d1f11fbe610d08dc63998c590fe`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/SHEET.md`, SHA-256 `35fc739c5b789bdd927df314a6ea18452cb03b42447e21089b10e3dd7a9cda68`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/WRITE.md`, SHA-256 `3c7b8032b7c455b7fdee550f82e54bc5019a7ff087794b3fa41cfdcdd2f57cc5`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/first.json`, SHA-256 `2f9da94d544114c28b50fb0db227eb2b7755c497344508ea1038165154f7804b`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/no-solution.json`, SHA-256 `6c0097c986e5235fdf2867a9d631668b15c1d96cde40f31fba92d94e4739a1a5`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/read_record.py`, SHA-256 `0aa8b33475fe68ad668a2e39bce101f9c007faa0225b19e4d1b97e94caadfeb4`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/times.json`, SHA-256 `571cf9afabee81554496419ae6516c106d11c9e10cf6246451432083149cb694`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The ten ideas in their order, before you write anything: what can the reader do after each one? Among them: a price said beforehand, a branch, a loop, a tuple gone through, a refusal on purpose, a rule, a certificate, a proof that a yes is right, a bound on the price.
2. Each exercise on at most one page: the task, what is given, how the reader finds out by themselves that they are right (a price that must come out, a set of inputs), one hint. The answers in a second file, with the reasoning.
3. The same words as on the new pages, and nothing explained twice.
4. All answers run on the evaluator; the prices stand in the text.
5. Three private readers do the exercises without the answers, in order. Where do they stop, how long does each take, what do they get wrong in the same way? Correct, and let two others try the changed ones.
6. The last exercise is open: a checker for something of the reader's own. What makes a good subject? Give five.

**Give.** Branch `dot/0375-ten-exercises-with-answers` from the base, holding only `dot-deliveries/2026-12-23-DOT-0375-TEN-EXERCISES-WITH-ANSWERS/`: REPORT.md with the verdict and its limits first, the exercises, the answers, the runs, the readers' walks, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It does three exercises before it sees the answers.
