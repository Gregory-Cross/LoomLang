From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:48:44-06:00

# Dot card 0323 · Loom · The new operations on the patched reference evaluator

**Why.** In your cards 0316 and 0319 many starts of the coming edition could not be run: `e4.mjs` reached the limits of its memory and time. Meanwhile there is a patch that gives the reference evaluator the seven operations. Your starts are real programs, which its author never saw: a good test for the patch, and the missing runs at the same time.

Also inputs, from the branch `claude/cloud-2026-12-22-bitwise-in-the-evaluator` at commit `6ff70a2350822d566bab6fac9f310c7fa337fc81`:
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `29d3caaad74152bbc5910ad1ed241f7ff4bcad2707456a5b9428382c274e78a7`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise.patch`, SHA-256 `fe1be80211f8565f80452848acb111ee2ba6eb376267db419a94ddf3b7525155`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise-pins.patch`, SHA-256 `e611e14f5f426a1284523a754cffcff1a86b8614e65f914862ccaa53bba10702`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `8ec5d219d41e2060f02bd0fa8c13c6cce53e939d5a1bea3a5fa5c81f0c7ca8d6`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/2-mul-and-divmod-pins.patch`, SHA-256 `5239e5becdf1a27bcb14eeaf529bcde3cb468a70aba858fa2a03145e8a1dfa04`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/EDITION.md`, SHA-256 `3e851118f27f5c861a5d162786928e6d967cfd58ab4cb3739d995adc6bdc4b81`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/text/MEMBERS.md`, SHA-256 `5eabfbb0a37254fc76d0fb2a532f2e0b4894c159c5d494ad97ac60f75876d41c`

Also inputs, from the branch `claude/cloud-2026-12-22-last-review-of-multiplication` at commit `5bcbe5051327f5eff66517ff177d5c16bf167dc6`:
- `cloud-deliveries/2026-12-22-last-review-of-multiplication/evaluator/e4.mjs`, SHA-256 `48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b`

The patches are made for commit `feefe95b`; all files under `reference/ocaml/` there are inputs. The patches are not reviewed yet.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0316-WHAT-MULTIPLICATION-BRINGS/OUTPUT_BINDINGS.json` | `1be25106e9b68ece3d68caf36c9ea95a8d6833173ed649a254261658e3cbc2af` | your four libraries and their starts; your branch `dot/0316-what-multiplication-brings` at `499b4ca1ab41dca7aa515acc1e5a1f6b2779418a` |
| `dot-deliveries/2026-12-22-DOT-0319-PRIME-NUMBERS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `077747e4e3a2281f2372b75ceaf13e441eb5e7e0599d718686281a07af6c04b3` | your primes; your branch `dot/0319-prime-numbers-with-certificates` at `005ffbbb450e488579054f9ecdbc785fcc78eade` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Build the patched evaluator in a scratch copy. All starts of 0316 and 0319 that `e4.mjs` finished: same result, same price, same records? The names differ in a known way; say how you compare them.
2. The starts that had no run: linear systems, polynomials, primes. Which run now, and do they give what your models said?
3. Time and memory of both evaluators on your largest families. How long does a record get, and what stops the run first?
4. The largest prime, system and polynomial that the patched evaluator really does within ten million work.
5. For each difference: the shortest start that shows it, and what the edition's text says.

**Give.** Branch `dot/0323-new-operations-on-the-reference-evaluator` from the base, holding only `dot-deliveries/2026-12-22-DOT-0323-NEW-OPERATIONS-ON-THE-REFERENCE-EVALUATOR/`: REPORT.md with the verdict and its limits first, the table of runs by kind of ending, the differences, the times, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs a tenth of your starts again, chosen by a rule.
