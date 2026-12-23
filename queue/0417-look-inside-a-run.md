From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:44:14-06:00

# Dot card 0417 · Loom · One page that shows a run

**Why.** Loom's strength is the record: every step, every price, every value with its name. But a record is a long file of JSON lines that nobody reads with pleasure. A visitor should see a run: here a value was made, here it was paid, here the program chose this branch, here it stopped and why. Whether it is published is for the owner to say; you prepare it.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `177af20b0aeebd8a27a4d2d39e11bfd81d75e73cb881423043c8684576354da6` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf of programs; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0411-A-SHORT-RECORD/OUTPUT_BINDINGS.json` | `ac8b525010e960a80f9ad5c323c58987cb7a3c16f4383ee09bcb55f9cd97b26f` | a short record; your branch `dot/0411-a-short-record` at `777520687ff25794011498934416ec8ba43542a5` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. One HTML file that works offline, no library, nothing loaded from outside, nothing sent anywhere. A visitor drops a record on it, or picks one of five examples inside.
2. What it shows: the program in a readable form; the steps as a list to walk through, with the place in the program marked; the values by name, with shared parts visible; the balance of work and construction over time; at the end the answer or the reason for the stop, and what was used.
3. Honest: it reads the record and doesn't recompute it. It says so. If something in the record doesn't fit together, it says what, and never shows a green mark for "correct".
4. Records from outside are data: nothing in them may be run as code or as HTML. Names with strange letters, very long names, a broken last line, 50 MB.
5. Keyboard, small screens, dark mode, readable for people who don't tell red from green.
6. A test without a browser as far as possible: the part that reads the record, on at least 200 records, against a reader of your own in Python.
7. Three strangers get one example and say what happened in the run. What did they get wrong?

**Give.** Branch `dot/0417-look-inside-a-run` from the base, holding only `dot-deliveries/2026-12-23-DOT-0417-LOOK-INSIDE-A-RUN/`: REPORT.md with the verdict and its limits first, the HTML file, the examples, the tests, what the strangers said, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It sees only the page and one record, and tells the run as a story.
