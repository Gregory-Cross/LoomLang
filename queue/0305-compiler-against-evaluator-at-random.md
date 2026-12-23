From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:39:10-06:00

# Dot card 0305 · Loom · Random programs: the compiled run against the evaluator

**Why.** A compiled Loom program must print the evaluator's record byte for byte. On our own machine we compare a few hundred programs at a time. Yours has nine processors and nothing else to do.

**Goal.** As many different programs as you can compare in two hours, and every difference with its smallest program. Needs the workshop of card 0302; without it, stop and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `af693470943a44625bb662b80ab1c9cbed2938ef2c8209731da3fc347f4b53f9` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `0c8596cea3af1b0ec03a4e8ef179cce60a920212cbaae7d9d013f3323fa796dd` | LoomLang at the base |
| `compiler/m2/development/e3_offer.py` | `190f884f895b1f53d317765a6f746f639b247028bdb5c39152377b6fd82fecaa` | LoomLang at the base |
| `compiler/m2/development/e3_stops.py` | `dc0d4bfd9c756ed3fb47063a2f2caacf755089deafba52ed953d715fb7e70c0a` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0299-RANDOM-PROGRAMS-OF-EDITION-3/REPORT.md` | `a7c2ded30aebae101317cca52897c088877fbb7bf1b9b8fdf9642ca9bd972544` | your random programs; your branch `dot/0299-random-programs-of-edition-3` at `6b99ff483a1d9f577e71c6a382485699158ca578` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The generator of 0299, extended if needed: programs of edition 3 that the compiler takes at the base (choices, analysis and stops, not rules), sizes and depths spread on purpose, widths around 32, 64 and 128 binary digits, loops of a few thousand turns, both observers, stops at all three points, allowances one below, at and one above the price.
2. Say how the programs are spread over the forms, and which forms are rare; steer until each pair of neighbouring forms occurs at least 50 times.
3. Compare the whole record, and count the outcomes by kind: both returned, both stopped, both failed. Two runs that fail alike for a wrong reason are no success.
4. Show that the comparison can fail: ten changes in the printed C text or the runtime, each noticed.
5. Shrink each difference to the smallest program and say which side is wrong by the pages. A stop because of the compiler's stated limit on depth is no difference; count it by itself.
6. A second run with the address and undefined-behaviour checkers on 2,000 of the programs.
7. One command to repeat a program by its number.

**Give.** Branch `dot/0305-compiler-against-evaluator-at-random` from the base, holding only `dot-deliveries/2026-12-22-DOT-0305-COMPILER-AGAINST-EVALUATOR-AT-RANDOM/`: REPORT.md with the verdict and its limits first, the counts, the differences with smallest programs, the command, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It repeats 100 programs by number on another machine and checks each difference.
