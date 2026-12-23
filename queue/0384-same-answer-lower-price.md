From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:22:26-06:00

# Dot card 0384 · Loom · Changes to a program that keep the answer and lower the price

**Why.** In this language a price belongs to the program as it is written, so nobody may silently make a program cheaper. A writer may: by writing another program with the same answer. A catalogue of such changes, each proved, tells writers how to save and tells the designers where the prices push people into bad habits.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0365-WHAT-THE-LANGUAGE-MADE-YOU-DO/OUTPUT_BINDINGS.json` | `8d06209fcbbbc7228e187b04aa44acef6e8c62bffe2510770015732ff24d990c` | what the language made you do; your branch `dot/0365-what-the-language-made-you-do` at `842dfd57aca4d57c08b96f5687d41579742ba0a3` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0362-A-PRICE-BOUND-WITH-ITS-GENERAL-PROOF/OUTPUT_BINDINGS.json` | `17a74bf02bd68d173aef1f9d1f95eea089d667b12c57c01f1ab97bbc8f0e056f` | a price bound with its proof; your branch `dot/0362-a-price-bound-with-its-general-proof` at `ae86fc44d7e364fc1d6c4ce8292dd777d71bc1d9` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does "the same answer" mean, for runs that end, that are refused, that are stopped, and that go on? Which of these may change, and what must a statement say about the grants?
2. Thirty changes, among them: a value named once instead of formed twice, a branch moved out of a call, a comparison taken once for three cases, a tuple read by rules, a call replaced by its body, a loop with one more argument. For each: when is it allowed, the proof, and the exact saving as a formula in the widths.
3. Ten changes that look right and aren't. The smallest program that shows it.
4. When does a change make a program dearer? Give the border.
5. A tool that finds places in a program where a change applies, and says the saving. It changes nothing by itself.
6. Your forty programs of 0365 under the tool: how much could be saved without a new operation? Check five of them by really changing them and running both.
7. Which prices push writers towards programs that are harder to read? One page for the designers.

**Give.** Branch `dot/0384-same-answer-lower-price` from the base, holding only `dot-deliveries/2026-12-23-DOT-0384-SAME-ANSWER-LOWER-PRICE/`: REPORT.md with the verdict and its limits first, the statements, the proofs, the counterexamples, the tool, the table, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It proves two of the changes on its own and tries to break three others.
