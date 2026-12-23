From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:40:18-06:00

# Dot card 0308 · Loom · The start documents that were not bound, and their runs

**Why.** Card 0302 bound only the reports of your earlier cards, not the documents, so 1,315 starts stayed unrun. That was a mistake of the card, not yours. The cards 0303 to 0307 have the same gap.

**This card closes it for all of them.** Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card and of the cards 0303 to 0307, with the SHA-256 given there and at the commit given in the table. For card 0306 also, at commit `298bc4e5996fe62d7d43c130a26790b99ecb7a5c`:
   - `cloud-deliveries/2026-12-22-review-of-five-programs/0268/SELFCHECK-start.json`, SHA-256 `3974d82e1ce455224fd11437eaded13c23e518f86665284dcda0184a0f6dd72d`
   - `cloud-deliveries/2026-12-22-review-of-five-programs/0268/REVIEW.md`, SHA-256 `cde9381934b5f086b8f38ec12ef386cc00dd8dc1835a9ede68a53163e1740185`

If you have already begun one of these cards, go on with it and use the files now.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0281-EVERY-PAIR-OF-FORMS/OUTPUT_BINDINGS.json` | `a55db3d925480a48030c6128bb0d0751e50790b9d2255210b46b546ac7bf54c6` | your 1,215 documents; your branch `dot/0281-every-pair-of-forms` at `eec72cfa7dc54a2f9da53c454a2938ebc2e05cd0` |
| `dot-deliveries/2026-12-22-DOT-0282-STARTS-FOR-RULES/OUTPUT_BINDINGS.json` | `444e4f377cbf8ad242121eb0a6f11519e9dd1e89eae69a639ef39f909eae4cb7` | your hundred starts for rules; your branch `dot/0282-starts-for-rules` at `b0c7f30fd5433e1006d250c9bb8a565326c93f1e` |
| `dot-deliveries/2026-12-22-DOT-0288-NAMES-BY-ORDER-OF-FORMING/OUTPUT_BINDINGS.json` | `a087f6f15173f63c3d74984073cf5f3f52d89ef67467413d2e358e49f9d2215a` | your translation of names; your branch `dot/0288-names-by-order-of-forming` at `3fe11db71e5e1a947c3bc4f62e2a086c4b30f12a` |
| `dot-deliveries/2026-12-22-DOT-0294-WHOLE-RECORDS-FROM-THE-PAGES/OUTPUT_BINDINGS.json` | `d4197be29fca157b599801f91cda27edd9662b805ce127e98879a99791b75f11` | your whole records; your branch `dot/0294-whole-records-from-the-pages` at `805c49e4e688504ff9ec9fdeddb8f6cfe0f22c0b` |
| `dot-deliveries/2026-12-22-DOT-0299-RANDOM-PROGRAMS-OF-EDITION-3/OUTPUT_BINDINGS.json` | `94665abc477a5469781fbcd3ccfd3604d979899334baba853db63fa5cf9699ce` | your generator; your branch `dot/0299-random-programs-of-edition-3` at `6b99ff483a1d9f577e71c6a382485699158ca578` |
| `dot-deliveries/2026-12-22-DOT-0268-RAMSEY-NUMBER-OF-FOUR-AS-A-PAPER/OUTPUT_BINDINGS.json` | `814a78da673164ae78937ce84f0367e43128f705672371101b052151db73da1e` | your first text on R(4,4); your branch `dot/0268-ramsey-number-of-four-as-a-paper` at `048972d6691b1e8cb5aa0659abe72f23beeb3708` |
| `dot-deliveries/2026-12-22-DOT-0260-INTEGERS-WITH-A-SIGN/OUTPUT_BINDINGS.json` | `3d3061227094ed45cd72d43bccc160eb4442a38bf9a7b16e223d0a89a2300b9f` | your integers with a sign; your branch `dot/0260-integers-with-a-sign` at `215c78f160533fabd2a12a892bfc7c5932b2d6a1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Check each file that you use against its binding.
2. With your workshop: run the 1,215 documents of 0281 and the hundred starts of 0282. Ending, result, work, construction, number of paid events, hash of the record.
3. Compare with the predictions that stand in those deliveries; change none of them. Sort each difference: your mistake, a silence of the pages, a possible fault of the evaluator, each with its smallest document.
4. Count the outcomes by kind, and name the documents that the evaluator refuses though you expected a run, and the other way round.
5. Which of the 1,315 are worth keeping as tests of edition 3, without two that test the same? A list with expected endings and prices.

**Give.** Branch `dot/0308-the-starts-that-were-not-bound` from the base, holding only `dot-deliveries/2026-12-22-DOT-0308-THE-STARTS-THAT-WERE-NOT-BOUND/`: REPORT.md with the verdict and its limits first, the table of runs, the differences with smallest documents, the list worth keeping, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It repeats 100 of the runs on another machine and checks every difference.
