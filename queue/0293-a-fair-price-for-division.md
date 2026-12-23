From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:00:13-06:00

# Dot card 0293 · Loom · A lower price for dividing numbers of about the same length

**Why.** The page DIVMOD charges for a round per binary digit of the first number, even if the quotient has only one digit. Before division enters an edition, its price should be fair, and the change is cheap only now.

**Goal.** A price for division that covers all work for every pair of numbers and is never far above it, with proof.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD-ZERO.md` | `0e3531e5935caf13e713ba1b4cf0d6956089f9ec578583d817b852ffd5fea52b` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The present price from the page, its reasons sentence by sentence, and its value for pairs of widths (100,100), (100,99), (100,50), (100,1), (1000,999).
2. How many rounds does the method of the page really need, as a function of both widths? Which comparisons and subtractions are made in each, and at which width?
3. A new price that depends only on the two widths, so that it is known before any digit is read. Prove that it covers the work of the page's method for all pairs, and give the largest quotient of price and work.
4. The construction and what is kept meanwhile: does anything change?
5. A second candidate that follows division by whole words. Does it stay independent of the machine?
6. Zero as divisor and a first number smaller than the second: price and ending.
7. The changed sentences of the page, old and new, and the thirty cases of the page's file recomputed.
8. A check over all pairs of widths up to 64 with the worst digits for each, by a program that counts the work.

**Give.** Branch `dot/0293-a-fair-price-for-division` from the base, holding only `dot-deliveries/2026-12-22-DOT-0293-A-FAIR-PRICE-FOR-DIVISION/`: REPORT.md with the verdict and its limits first, the proofs, the new price, the changed text, the cases, the count, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It tries to find a pair of numbers whose work the price doesn't cover.
