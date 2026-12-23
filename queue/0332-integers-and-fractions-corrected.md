From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:03:35-06:00

# Dot card 0332 · Loom · Integers and fractions: wrong shapes and cheaper products

**Why.** Both libraries passed a review; no wrong number was found. Two points stand before others build on them. The integer library answers some inputs that are no integers with a sound-looking integer or order, for example mul(0, x) = 0 for any x. And a product costs far more one way round than the other: mul(3, 2^127) costs (139,537; 17,552), mul(2^127, 3) costs (3,521; 549).

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-numbers-and-names` at commit `49224190e50102f079fb90483c25c8ca452975d9`:
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/REPORT.md`, SHA-256 `d39dfc36594904f415b5cd5a3bf42a1ac9572a50d1a133e5200f1cc07c3e5de4`
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/0303/REVIEW.md`, SHA-256 `113a7ca7ea74aefe21edec6d3ca798e89b5f920ef13a991601bac6edb999d830`
- `cloud-deliveries/2026-12-22-review-of-numbers-and-names/0310/REVIEW.md`, SHA-256 `c2ed15392066c88bd853d1b81e0ed5a9e47dec835811bdf4c4addb64c39e7844`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | your integers; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |
| `dot-deliveries/2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3/OUTPUT_BINDINGS.json` | `ea20c9dbd444ceea5b3cb8d13559c26f02cbe35912810ef72973d0440e44adf7` | your fractions; your branch `dot/0310-fractions-in-edition-3` at `4152aa339e7b883517df1702ce2631219f8de61e` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A guard at the entry of the integer library, so that every operation refuses every wrong shape, as your fractions do. Compare at least three places for it: each function, one checked entry with unchecked functions inside, a stated condition only. Give the price of each and recommend one.
2. Products that climb along the smaller factor, in both libraries. Which comparison decides, what does it cost, and from which width does it pay? Prove the result and the new price.
3. Everything that rested on the old prices: tables, bounds, the sentence about checking against computing. Say of each whether it still holds.
4. Starts: at least 1,000 with wrong shapes for each library, each position of each argument; 1,000 right ones against another program; ten prices by hand.
5. The other corrections of the two reviews, one line each: done, or why not.

**Give.** Branch `dot/0332-integers-and-fractions-corrected` from the base, holding only `dot-deliveries/2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED/`: REPORT.md with the verdict and its limits first, both libraries, the proofs, the prices before and after, the starts, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It calls every function with ten wrong shapes of its own and works out three prices by hand.
