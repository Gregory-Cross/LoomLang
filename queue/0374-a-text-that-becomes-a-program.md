From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:43:52-06:00

# Dot card 0374 · Loom · A text that people write, turned into a program without hidden cost

**Why.** Programs of edition 3 are written today as nested lists of data, which nobody can read with pleasure. You wrote that named fields, loops, comparisons and imports could begin as a mere notation that is translated, without a new form in the language. An experiment shall show whether that holds: a small translator outside the language. It decides nothing about the final notation.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0365-WHAT-THE-LANGUAGE-MADE-YOU-DO/OUTPUT_BINDINGS.json` | `8d06209fcbbbc7228e187b04aa44acef6e8c62bffe2510770015732ff24d990c` | what the language made you do; your branch `dot/0365-what-the-language-made-you-do` at `842dfd57aca4d57c08b96f5687d41579742ba0a3` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Collect the wishes from DESIGN.md (what does it say about writing programs?) and from your detours. Then the smallest notation that serves them, on one page: definitions, let, numbers, tuples with named fields, choices with branches, rules, calls, a loop as a self call, comparisons that give a branch at once, imports from a library.
2. Rule for everything: a reader of the text must be able to say where work is paid. What costs, looks like something that costs. Nothing is added silently.
3. The translator, small enough to be read, with a map from each place of the program back to the text. Same text, same program, byte for byte.
4. Its counterpart: from a program back to the text. There and back must give the same program. Try it on all programs of your cards.
5. Messages: 40 mistakes that people make. Each message names the line, the word and what was expected.
6. A refusal or a cut in a run: shown at the place in the text, with the price up to there.
7. Three checkers of the gallery written anew in the text. How many lines, how do two private readers get on who have never seen the old form?
8. What can't be said well in this notation, and is the notation or the language to blame?

**Give.** Branch `dot/0374-a-text-that-becomes-a-program` from the base, holding only `dot-deliveries/2026-12-23-DOT-0374-A-TEXT-THAT-BECOMES-A-PROGRAM/`: REPORT.md with the verdict and its limits first, the page of the notation, the translator and its counterpart, the messages, the three checkers, the readers' remarks, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes a program from the page of the notation alone and looks for a cost that the text hides.
