From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:24:32-06:00

# Dot card 0351 · Loom · Edition 3 on one page

**Why.** The page of the edition is exact and long. Somebody who writes programs needs a sheet to look things up: each form, what it gives, what it costs, how it can end. It must not say anything that the page doesn't.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0333-TESTS-OF-RULE-SELECTION/OUTPUT_BINDINGS.json` | `15755eda47959763584c09333cfb81b937998c2020bfba12e432699bc0c151a1` | your table of rule selection; your branch `dot/0333-tests-of-rule-selection` at `aed53d734abf28931628838fd8f2e1bf5516aee7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. One page, at most 70 lines: values, forms, prices of each, order of evaluation, endings, rules and jumps, the smallest whole start. Use the decided names (the k-th value formed is value k).
2. For each price a small example with numbers, run on the evaluator.
3. For each line the sentence of the edition on which it rests, in a second file. A line without such a sentence goes.
4. What can't be said briefly without becoming wrong? List it with a pointer into the edition instead.
5. Give the sheet to two private readers with the task to write three small programs and to say their prices before running them. What went wrong, and what did you change?

**Give.** Branch `dot/0351-edition-3-on-one-page` from the base, holding only `dot-deliveries/2026-12-23-DOT-0351-EDITION-3-ON-ONE-PAGE/`: REPORT.md with the verdict and its limits first, the sheet, the file of sentences, the runs, the readers' programs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks every number on the sheet against the edition and writes one program with nothing but the sheet.
