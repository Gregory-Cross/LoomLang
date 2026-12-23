From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:44:11-06:00

# Dot card 0416 · Loom · The digit algorithms proved in Lean

**Why.** Tests on 100,000 pairs say much about seven functions and nothing about the pair that nobody drew. The long division has a famous place, the correction of a guessed digit, that random tests hardly ever reach. Lean can close that, for the algorithm, before the C code goes in.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

This is a large card. Deliver it in parts if you like, each part finished: the bitwise operations and shifts first, then the product, then the division.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `compiler/m2/runtime/m1_nat.c` | `60cf4fec36e3541e4f6e6a6274cb116bc68ef80f44c39f32dfdd39baec57da7a` | LoomLang at the base |
| `compiler/m2/runtime/m1_nat.h` | `1beba064b08c6fadd4e34e9cb6fdd3cfa236959f5f5f649c044e93582b4e405d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0407-SEVEN-OPERATIONS-IN-C/OUTPUT_BINDINGS.json` | `d3443f11b4b1dca9b1ec47021f9aa5713c2a0051d70e8305eb9d8217469f0898` | seven operations in C; your branch `dot/0407-seven-operations-in-c` at `365d1ee20021835cc3d274e1331b7a47522ca726` |
| `dot-deliveries/2026-12-22-DOT-0293-A-FAIR-PRICE-FOR-DIVISION/OUTPUT_BINDINGS.json` | `4e8268d5443ae18e124f5f7e980d52f4bae756936b4062edd048fc7ca2f483de` | what a division costs; your branch `dot/0293-a-fair-price-for-division` at `7c72695f0519a164db9ea9bb6ac30fa484bcfdc9` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A model in Lean 4, core library only: numbers as lists of digits in the base of the C code, each function as it runs through the digits, with a counter for its steps.
2. For each function: the result is the right number, in the one allowed form (no leading zero digit); the counter never exceeds the price's part for steps; the room is as large as was reserved.
3. For the division: the guess, how far it can be wrong, the correction, the last remainder. An example of a pair where the correction happens, for the tests of the C code.
4. How close is the model to the C code? Line by line beside each other, on a page. What does the proof not say: the machine's words, memory, the compiler?
5. A check that the theorems say what they should: three wrong versions of the algorithms, for each the place where the proof fails.
6. No `sorry`, no new axioms, no tactics that trust a compiler; print what each theorem rests on.

**Give.** Branch `dot/0416-digit-algorithms-proved` from the base, holding only `dot-deliveries/2026-12-23-DOT-0416-DIGIT-ALGORITHMS-PROVED/`: REPORT.md with the verdict and its limits first, the Lean files, the page beside the C code, the pairs for the tests, the wrong versions, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads only the statements and says in its own words what is proved.
