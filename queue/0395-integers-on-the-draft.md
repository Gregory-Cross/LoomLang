From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:43:00-06:00

# Dot card 0395 · Loom · Integers with a sign, on the draft with real multiplication

**Why.** The owner has decided how the edition after next will have integers: not as something made of pairs that each library invents anew, but as their own two rows of numbers beside the natural ones. The remainder is never negative, and dividing by zero gives the pair of zero and the number. Until then programs need a library on the draft with seven operations, and that library shows what the built-in form must do.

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

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `reference/ocaml/run.py` | `00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `3f6364fc65f7b330bb372536b5b0fa445bd70d442e74e1ac0706ea379b542430` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `f2afc524f36c2ebae8b1d1959cf1cf73922bfd01adb33e7d43dd305581b6d2f1` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `194631c80a482cdd4b2a64597a8984c98651349bea35963c94623e519a35a051` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `de3bd8068b4affe55722eb8b473d9c21ae1bd22f946f0f6125672338628e1b08` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0373-YOUR-PROGRAMS-WITH-REAL-MULTIPLICATION/OUTPUT_BINDINGS.json` | `c482d512341b731184ae65f74c491b65ccc2ba4c083395a9f6c4cb3d5be86c89` | your programs with real multiplication; your branch `dot/0373-your-programs-with-real-multiplication` at `5081503ed05a89a7ef9a510704a180b83aae1bb1` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | integers as two rows; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The laws first: one form for each integer, one zero; add, subtract, multiply, negate, compare, size, quotient and remainder, common divisor, power. For division the four cases of signs and zero in a table, with the decided rule. Compare with what five other languages do, from sources that you opened.
2. The library on the draft. For each function the proof that its answer is in the one form and right, and the price as a formula.
3. At least 5,000 comparisons with a program of your own, the borders among them.
4. The price against your old library of 0361, by size. What does the sign cost?
5. Fractions on top of it, in lowest terms. Two of your checkers, Pell and matrices, with the new library.
6. What would built-in integers save beside this library? Work out for add, multiply and divide a price in the way of the natural ones, PROPOSED. Where does a sign need a step of its own?
7. Two pages for the designers: what the library taught you about the built-in form, and which of its rules you would question.

**Give.** Branch `dot/0395-integers-on-the-draft` from the base, holding only `dot-deliveries/2026-12-23-DOT-0395-INTEGERS-ON-THE-DRAFT/`: REPORT.md with the verdict and its limits first, the laws, the library, the proofs, the comparisons, the two pages, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It divides twenty pairs by hand and compares, and rebuilds one function.
