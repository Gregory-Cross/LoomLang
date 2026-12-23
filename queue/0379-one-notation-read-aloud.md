From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:03:00-06:00

# Dot card 0379 · Loom · The same program in three notations: which one can people read?

**Why.** Your notation of 0374 names every place on a line of its own. It is exact, and it is close to the data. Before anybody decides on a notation there should be others beside it. An experiment, not a decision.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `docs/design/DESIGN.md` | `464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0374-A-TEXT-THAT-BECOMES-A-PROGRAM/OUTPUT_BINDINGS.json` | `890a3bfa048f90c6b303206bf1b7f0fb4bb62d5ebaf73a21d6ad6740381ce4c0` | a text that becomes a program; your branch `dot/0374-a-text-that-becomes-a-program` at `4a306e8012fbd9f5891a01da6fdaf7e183254b9d` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What must a reader be able to do with a program? Write ten tasks before you design: say the result, say the price, find the place where it stops, change a bound, find a planted mistake.
2. Two more notations beside the first: one with nested expressions as in mathematics, and one that is as short as possible but still shows every cost. Each on one page. In each, what costs looks like something that costs.
3. Translators for both, there and back, giving the same program byte for byte on all programs of your cards. A place without a name of its own gets one by a rule that a person can work out.
4. Five programs in all three, from ten lines to a real checker.
5. Six private readers, two for each notation, do the ten tasks. Which mistakes belong to the notation, and which to the language?
6. What do other languages do whose programs are meant to be read exactly? Sources that you opened.
7. Two pages for the designers: what each notation makes easy, what it hides, which open questions only the owner can settle. No winner by taste; give the evidence.

**Give.** Branch `dot/0379-one-notation-read-aloud` from the base, holding only `dot-deliveries/2026-12-23-DOT-0379-ONE-NOTATION-READ-ALOUD/`: REPORT.md with the verdict and its limits first, the two notations, the translators, the programs, the readers' results, the two pages, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It does the ten tasks in the notation that it likes least.
