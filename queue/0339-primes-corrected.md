From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:13-06:00

# Dot card 0339 · Loom · Prime certificates: the missing tests and a better example

**Why.** The checker is right: a review proved that no composite number gets the answer prime. But all 241 wrong proofs in your tests are about numbers that are prime, so three damaged programs pass every one of them and still call 4 prime. The page defines a prime so that 1 fits.

Also inputs, public branch `claude/cloud-2026-12-23-review-of-examples-and-theorem` at commit `7ebbc4a87587373c6d5075b677f34dddff6c7276`:
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/2-primes/REVIEW.md` SHA-256 `eee7e90f91cd280a6f743f3f0d243963aa31684527227c888594f7bfcd5b5ffd`
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/2-primes/eight.txt` SHA-256 `eb0bc96184f4aa61e874333e4eefe7945e403da25193a6f13eb4ae5df4fe8113`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0319-PRIME-NUMBERS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `077747e4e3a2281f2372b75ceaf13e441eb5e7e0599d718686281a07af6c04b3` | your checker and page; your branch `dot/0319-prime-numbers-with-certificates` at `005ffbbb450e488579054f9ecdbc785fcc78eade` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The eight inputs, and your own search for more programs that are damaged and still pass. When is the test set good enough? Give a rule, not a feeling.
2. The corrections of the review, one line each: done, or why not.
3. The page with the example 27*2^56+1 or a better one, a definition of a prime that is right for 1, and only commands that exist. At most 100 lines.
4. How does the price grow with the number of digits, on edition 3 and with the coming multiplication? A table up to the largest that fits ten million work, with a proof of the growth.
5. What is the largest prime whose certificate fits, and what would be needed for one of 100 digits?

**Give.** Branch `dot/0339-primes-corrected` from the base, holding only `dot-deliveries/2026-12-23-DOT-0339-PRIMES-CORRECTED/`: REPORT.md with the verdict and its limits first, the tests, the damaged programs, the page, the table, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants five faults in the checker and looks whether your set notices them.
