From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:44:27-06:00

# Dot card 0389 · Loom · Prices for the binary operations that fit what is read

**Why.** You found that the draft charges "and" for both numbers in full although only as many digits as the shorter one has are ever needed: with 1,024 digits against one, that is far too much. Shifts have a similar oddity. Prices can still be changed before the edition is adopted, and hardly afterwards.

Also inputs, from the branch `claude/cloud-2026-12-22-bitwise-in-the-evaluator` at commit `6ff70a2350822d566bab6fac9f310c7fa337fc81`:
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `29d3caaad74152bbc5910ad1ed241f7ff4bcad2707456a5b9428382c274e78a7`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/REPORT.md`, SHA-256 `eda0bad23baa159b370da5a1b4180aa9812a7e7fa40424f98c1885201b9bd938`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/compare/names-stand-in-after-2.patch`, SHA-256 `8aac220b13fe844138f264470ba2536e27881b2da5328d3b3cd72218857766e8`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/compare/names-stand-in.patch`, SHA-256 `47ce7a6fe6ad35aec914cb5e3e148301c55356cdf4b01cde92c701843bddd997`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise-pins.patch`, SHA-256 `e611e14f5f426a1284523a754cffcff1a86b8614e65f914862ccaa53bba10702`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise.patch`, SHA-256 `fe1be80211f8565f80452848acb111ee2ba6eb376267db419a94ddf3b7525155`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/2-mul-and-divmod-pins.patch`, SHA-256 `5239e5becdf1a27bcb14eeaf529bcde3cb468a70aba858fa2a03145e8a1dfa04`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `8ec5d219d41e2060f02bd0fa8c13c6cce53e939d5a1bea3a5fa5c81f0c7ca8d6`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/BUILD-ORDER.md`, SHA-256 `e1a29d0fd6b42681a16d14058f6b93bff88b177be8a937e0e6ec727d73e5adc0`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/CHANGES.md`, SHA-256 `d72d5671b68a054d643c2c66572fdb6a8d1a45ac02acc66e23774b3a3b6f4934`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/EDITION.md`, SHA-256 `3e851118f27f5c861a5d162786928e6d967cfd58ab4cb3739d995adc6bdc4b81`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/EXAMPLE.md`, SHA-256 `ddff74850ba9dd587b590b3770a088f5788a53e9d6407ebc44f16865a29ec82c`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/MEMBERS.md`, SHA-256 `5eabfbb0a37254fc76d0fb2a532f2e0b4894c159c5d494ad97ac60f75876d41c`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/division/DIVISION-PRICE.md`, SHA-256 `af869735b655f74c3ee77dcf2d1c30916eba7c705e92a0c9aa4e1ff28ba05324`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/pages/CHANGED-SENTENCES.md`, SHA-256 `94139a8a5b49eca63c38f4bdac58f56d775b9fcb959b2afab663af879cfcc852`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/runtime/README.md`, SHA-256 `e31ad07070b3e3f7e673050373567befc52ef9056e25822ed297ec439910b52e`

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-bitwise-patches` at commit `f2d7a71ec3e17621ec2a38b80c65850dfb684624`:
- `cloud-deliveries/2026-12-22-review-of-bitwise-patches/REPORT.md`, SHA-256 `9f6285a051d1f7e8fbe747e059404feafc82aedf53aae2f08cd7c8a0fc22746b`
- `cloud-deliveries/2026-12-22-review-of-bitwise-patches/corrections/1a-limit-of-the-build.patch`, SHA-256 `e9b8590fb492fea372bec2601c341fa484c181d0df6bb848090b26b94631bc5e`
- `cloud-deliveries/2026-12-22-review-of-bitwise-patches/corrections/2a-limit-for-products.patch`, SHA-256 `969f502157379e02b868cb67a37606de28be5cd8bf88da04fe1d092e70ec5deb`
- `cloud-deliveries/2026-12-22-review-of-bitwise-patches/corrections/3-text.patch`, SHA-256 `95953c35cea32ef1f7f568321ad98995a384e4c4a0034e225660c4c281857e6c`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0381-WHAT-THE-BINARY-OPERATIONS-ARE-FOR/OUTPUT_BINDINGS.json` | `53a1410718acc5e3888c4344d12430b9d3df68105fce757f2b4c00877f589576` | what the binary operations are for; your branch `dot/0381-what-the-binary-operations-are-for` at `7bd7f341af244c4f744ea7cd1b18968442320f55` |
| `dot-deliveries/2026-12-22-DOT-0293-A-FAIR-PRICE-FOR-DIVISION/OUTPUT_BINDINGS.json` | `4e8268d5443ae18e124f5f7e980d52f4bae756936b4062edd048fc7ca2f483de` | a fair price for division; your branch `dot/0293-a-fair-price-for-division` at `7c72695f0519a164db9ea9bb6ac30fa484bcfdc9` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. For each of the five: a schedule written out step by step, from the widths alone to the finished number: what is read, what is counted, what is written. What must be known before the step is paid for?
2. The exact cost of that schedule as a formula in the widths, with a proof that it is never too low for any pair of numbers of these widths. Where does it depend on the digits themselves? The price may not.
3. Compare with the draft's prices: a table by widths, the largest ratio in each direction. When is the draft too low? That would be the serious case; look hard.
4. The new formulas in as few words as the old ones, or a reason to keep the old. A simple price that is a little too high can be better than an exact one that nobody remembers: give both and say what each loses.
5. Your six programs of 0381 with both price lists.
6. What changes in the text, in the record and in the evaluator if the owner takes the new prices? A patch for the text; for the evaluator only the list of places.

**Give.** Branch `dot/0389-a-price-for-the-digits-really-read` from the base, holding only `dot-deliveries/2026-12-23-DOT-0389-A-PRICE-FOR-THE-DIGITS-REALLY-READ/`: REPORT.md with the verdict and its limits first, the schedules, the proofs, the tables, the formulas, the patch for the text, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It works out one schedule on its own and looks for a pair of numbers that costs more than its price.
