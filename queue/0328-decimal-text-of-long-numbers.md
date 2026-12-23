From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T00:45:16-06:00

# Dot card 0328 · Loom · Decimal text of long numbers in the reference evaluator

**Why.** With multiplication and shifts numbers become long. A review found that writing them as decimal text takes most of the time and grows with the square of the length: 1 times 2^131,071 takes about four seconds, 2^1,048,575 more than twenty-five. The reference evaluator must stay exact and easy to read; it needn't be fast, but it should be usable.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-bitwise-patches` at commit `f2d7a71ec3e17621ec2a38b80c65850dfb684624`:
- `cloud-deliveries/2026-12-22-review-of-bitwise-patches/REPORT.md`, SHA-256 `9f6285a051d1f7e8fbe747e059404feafc82aedf53aae2f08cd7c8a0fc22746b`

Also inputs, from the branch `claude/cloud-2026-12-22-bitwise-in-the-evaluator` at commit `6ff70a2350822d566bab6fac9f310c7fa337fc81`:
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise.patch`, SHA-256 `fe1be80211f8565f80452848acb111ee2ba6eb376267db419a94ddf3b7525155`
- `cloud-deliveries/2026-12-22-bitwise-in-the-evaluator/patches/1-bitwise-pins.patch`, SHA-256 `e611e14f5f426a1284523a754cffcff1a86b8614e65f914862ccaa53bba10702`

All files under `reference/ocaml/` at the base are inputs.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Where does the time go: writing, reading, prices, comparisons? Measure at five lengths and give the growth of each part.
2. The simplest exact way that is much faster, for example cutting the number in halves by powers of ten. No outside library. Say what you gave up and why, with at least three ways compared.
3. A proof that each number still gives the same text, with no gap for zeros inside the number, on a scale that a reader checks in ten minutes. The same for reading, if you change it.
4. Same bytes: all suites of `run.py`, 10,000 numbers around powers of two and ten, 200 numbers up to a million binary digits against another program.
5. The patch, as small as possible, on the base and on the base with patch 1. The time before and after.
6. At which length does it stop to be worth it? A small number must not become slower by more than the spread.

**Give.** Branch `dot/0328-decimal-text-of-long-numbers` from the base, holding only `dot-deliveries/2026-12-23-DOT-0328-DECIMAL-TEXT-OF-LONG-NUMBERS/`: REPORT.md with the verdict and its limits first, the measurements, the patch, the proof, the comparisons, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the proof and tries ten numbers that it chooses itself.
