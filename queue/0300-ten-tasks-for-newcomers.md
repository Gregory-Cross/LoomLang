From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:40:57-06:00

# Dot card 0300 · Loom · Ten first tasks for people who want to help

**Why.** Two strangers have offered help within one day, each with a coding assistant and some hours of it to spend, one of them without any experience of working on a shared repository. Good first tasks don't exist yet.

**Goal.** Ten tasks that each stand alone, are useful, and can be judged by somebody who doesn't trust the helper.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `README.md` | `07c11f6b90e7a631af5248758264bfcb13a9dd5a43b50ab8a39327d5def24d59` | LoomLang at the base |
| `compiler/m2/editions/E3/QUESTIONS.md` | `ab87ba98add5e1b60f839a03251bb45d519bf486c2fc5c54e986e76cbb121e04` | LoomLang at the base |
| `compiler/m2/editions/E3/BYTE-CASES.md` | `5e055012c415b23295259b9ec6c7c81d9ff789518d282358df1bfcd88a4ad283` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What makes a task fit: it lives in a folder of its own, changes no existing file, needs only public files, has a check that decides about most of it, and stays useful if the language changes a little. Say which of these each task meets.
2. Ten tasks of three sizes: an evening, a weekend, a week. Among them at least two that need no programming, two evaluators in other languages, one tool that shows a run, and one of pure mathematics.
3. For each: the purpose in three sentences; the files to read, in order; what is delivered; how the helper checks it alone; how we check it without running unknown code first; the usual mistakes.
4. For each a text that the helper can paste into a coding assistant, complete by itself.
5. Leave out everything whose rules are about to change: the names of values in a record, and what a record looks like in detail.
6. A page of at most 60 lines on how to contribute, for somebody who has never done it: copy, branch, change, request, what happens then, what is not accepted. Friendly, plain, no promise about when an answer comes.
7. Try two of the small tasks yourself from their text alone, and mend the text where you got stuck.

**Give.** Branch `dot/0300-ten-tasks-for-newcomers` from the base, holding only `dot-deliveries/2026-12-22-DOT-0300-TEN-TASKS-FOR-NEWCOMERS/`: REPORT.md with the verdict and its limits first, the page on contributing, the ten tasks with their texts, the two trials, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gives two tasks to a fresh assistant, and the owner reads the page before anything is published.
