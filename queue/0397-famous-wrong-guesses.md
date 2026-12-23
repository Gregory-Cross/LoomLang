From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:43:10-06:00

# Dot card 0397 · Loom · Famous wrong guesses, each refuted by one number

**Why.** Some guesses of great mathematicians stood for a hundred years until somebody found one example against them. Such an example is the best certificate there is: a few numbers, and anybody can check them. It is also the best thing to show to a visitor. Euler thought that four fifth powers never add up to a fifth power; Fermat thought that his numbers were all prime.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0339-PRIMES-CORRECTED/OUTPUT_BINDINGS.json` | `6d91b256c5a111fd6236368b8383a25488b3b1e6344f31f4ddb66456e2787b84` | primes; your branch `dot/0339-primes-corrected` at `5e1886627d89bf257516809f052d4f6551bc3f01` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Eight guesses that a single finite example refutes, with their history from sources that you opened: who guessed, when, who found the example, how. Leave out any whose history you can't confirm.
2. For each a program in edition 3 that gets the example and answers "refutes it", "doesn't refute it" or "isn't an example at all". It must check everything that the guess demands of an example; that is where the mistakes hide.
3. Proof on half a page each: why does the answer "refutes it" really refute the guess?
4. Prices, and what the same would cost with a built-in multiplication.
5. At least twenty near misses for each: almost right numbers, trivial solutions, zero, equal numbers.
6. One of the eight as a page for visitors with a command to copy, in the words of the gallery. The other seven in five lines each.
7. One guess that can't be refuted in this way, and why.

**Give.** Branch `dot/0397-famous-wrong-guesses` from the base, holding only `dot-deliveries/2026-12-23-DOT-0397-FAMOUS-WRONG-GUESSES/`: REPORT.md with the verdict and its limits first, the histories, the programs, the proofs, the near misses, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It refutes two of the guesses by hand and tries a near miss of its own on each program.
