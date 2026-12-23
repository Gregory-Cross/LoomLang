From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:04:43-06:00

# Dot card 0407 · Loom · Seven operations in C, exact and within their price

**Why.** The next edition gets product, quotient with remainder, and, or, xor and two shifts. The compiled programs need them in C. These functions depend on nothing that is still being decided, so they can be written now. In a1_nat.c you see how add, sub and compare are done: which digits a number has in memory, who allocates, how a function says that it can't.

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

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-prices` at commit `3b0dbac928b7ad7c5ebb9077a3fceeba446f59eb`:
- `cloud-deliveries/2026-12-23-review-of-prices/0389-prices/OWN-SCHEDULE.md`, SHA-256 `c7c262fe94b5289e027c8d62edb21869c9bf5ec6c3eefc06cfbb01604e99690f`
- `cloud-deliveries/2026-12-23-review-of-prices/OWNER.md`, SHA-256 `2a901528a3a298537b62998b991bd20e2b00bb88f4151ddcf9752912dc599fcb`
- `cloud-deliveries/2026-12-23-review-of-prices/REPORT.md`, SHA-256 `f863061981eb9ce67862acf90a7ef09a28dfbbf93b8a5b5a5fd21cd6c35f9578`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished, the bitwise ones first.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `e0d359ef385efc6d83d81fc78d90750bf6e02a69a9d724682af4273d9a72e82a` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `compiler/m2/runtime/m1_nat.c` | `60cf4fec36e3541e4f6e6a6274cb116bc68ef80f44c39f32dfdd39baec57da7a` | LoomLang at the base |
| `compiler/m2/runtime/m1_nat.h` | `1beba064b08c6fadd4e34e9cb6fdd3cfa236959f5f5f649c044e93582b4e405d` | LoomLang at the base |
| `compiler/m2/runtime/m1_internal.h` | `1239a433ec09a72e68fbed906d0b6c3c2901a8ad91eef23e79e7ac1e224263d7` | LoomLang at the base |
| `compiler/m2/runtime/m1_runtime.h` | `f4b37385338039b596e6e07c884bbdeefaa30cb7af185f18c5e3b8b1ac13901f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0293-A-FAIR-PRICE-FOR-DIVISION/OUTPUT_BINDINGS.json` | `4e8268d5443ae18e124f5f7e980d52f4bae756936b4062edd048fc7ca2f483de` | what a division costs; your branch `dot/0293-a-fair-price-for-division` at `7c72695f0519a164db9ea9bb6ac30fa484bcfdc9` |
| `dot-deliveries/2026-12-23-DOT-0401-FIVE-RESULTS-AFTER-THE-PRICE-REVIEW/OUTPUT_BINDINGS.json` | `9552bd71a9c8f770fcef09fcc6ecaa0c4ffef3be3ec466b8ec1980e35ec7222b` | five results after the price review; your branch `dot/0401-five-results-after-the-price-review` at `403b37a742d368e20c93a0bc4e5cc209b1d9a411` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. In your own words: the form of a number in memory, the duties of a function of a1_nat.c towards its caller, and what it may assume.
2. The seven functions in the same manner, plain C, no other library, no floating point, no compiler tricks. Sizes first, then room, then digits, as the prices ask for. Every bound on an index or a size has a reason in a comment of one line.
3. For each a proof on half a page: the result is right, no index leaves its room, no size runs over.
4. How many steps does each really take, counted in digits and not in seconds, against the price? The working room against the price's part for it.
5. The checks: all pairs of small numbers completely; at least 100,000 drawn pairs up to some thousand digits against Python's integers; the borders: zero, one, powers of two and their neighbours, equal numbers, very unequal lengths, shifts by nothing, by more than the length, by a number too large for the machine. Warnings of the compiler as errors, two levels of optimization.
6. Ordinary checks only. If something would need memory faults planted or memory checkers, leave it out and say so.
7. A page for the one who builds them in: what is easy to get wrong.

**Give.** Branch `dot/0407-seven-operations-in-c` from the base, holding only `dot-deliveries/2026-12-23-DOT-0407-SEVEN-OPERATIONS-IN-C/`: REPORT.md with the verdict and its limits first, the C files, the proofs, the counts, the checks, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It divides two numbers by hand along your code and looks for an index without a reason.
