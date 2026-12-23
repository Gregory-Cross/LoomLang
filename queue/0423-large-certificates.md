From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:23:32-06:00

# Dot card 0423 · Loom · Four large things that a reader can check

**Why.** So far the certificates in our gallery are small. Loom's promise is that a reader needn't trust the finder, and that promise is most interesting when the object is large. How far does edition 3 carry, and what breaks first: the price, the size of the document, the record, or the reader's patience?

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
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |
| `dot-deliveries/2026-12-23-DOT-0393-SEVEN-RESULTS-PUT-RIGHT/OUTPUT_BINDINGS.json` | `2fd24de6b27945ea0b33b54be02f302c5440f571583ab3f9082ca38575d00642` | seven corrected results; your branch `dot/0393-seven-results-put-right` at `d1f34a223209b1221c8305e3dc67dab50c4b7d18` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Four known objects from the literature that are hard to find and easy to check, each cited (SOURCE) and rebuilt or typed in by you, of growing size. For example: a square cut into different squares; a set of 2^8 cubes for Keller's question in eight dimensions, all pairs to be checked; a large set of points without three in a line or without a full card set; a graph with a stated symmetry and girth. Choose others if they teach more.
2. For each a checker in edition 3 with a proof on a page that an accepted certificate means what it says, and the price as a formula.
3. Run them. Where a run is too large for your limits, the largest part that fits, and an estimate for the whole, marked as such.
4. What grows how: document, work, construction, record, time, memory? One table. What breaks first?
5. The cheapest certificate for each: can the reader compute part of it (a symmetry, a difference pattern) and check less?
6. Ten wrong certificates for each, near misses included.
7. What would you need from the language for a hundred times the size? Three wishes in order, each with its best counter-argument.

**Give.** Branch `dot/0423-large-certificates` from the base, holding only `dot-deliveries/2026-12-23-DOT-0423-LARGE-CERTIFICATES/`: REPORT.md with the verdict and its limits first, the checkers with proofs, the runs, the table, the wishes, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes the smallest of the four and checks a piece of it by hand along the program.
