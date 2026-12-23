From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:07:05-06:00

# Dot card 0272 · Loom · The price of a step against the work of the machine, corrected

**Why.** A reviewer recounted your table of 0255: the 186 loops and the 373 controls agree. But the inequality in line 90 of the report is false when the first number has two bits and the second is zero; the bound for subtraction that it should support is still right. The report also counts one file too many or too few among its C and header files.

**Goal.** The corrected table and theorem, complete, so that they can be used.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `3419332e24c808da6fb13d9f24c2227513692fdf593aeeb9ae49356dbaf553b8` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `88db1411fe9cb2b9d4b3c12a7aa716ec8c94c083f72241d29110f66632565eac` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `c2b975a18f069ac5b5fb5aa4da07689e554c1b3cdab2879e56f5384c2d67251f` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4` | LoomLang at the base |
| `compiler/m2/runtime/a1_case.h` | `1b496572b09542a819689ea5173c7acf7b72888d20c939aeecf64e88ceaa51d3` | LoomLang at the base |
| `compiler/m2/runtime/a1_analysis.h` | `e73d1d044a7d933cb44a0d54ac2315c36a488f8006a0ee0e92c7802aa0c8695d` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/GET.md` | `e094f3ac4d444087d3ece65a6aba8f63082fb040a732360b3b45109fe018bb35` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0255-DOES-THE-PRICE-COVER-THE-WORK/REPORT.md` | `65107ff4a21711a5e569199da0b0dac566ba72431486c1ab1bf2c717a8610aac` | your report of 0255; your branch `dot/0255-does-the-price-cover-the-work` at `b7f78a03589626bc3ddab8126034a339c8257991` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. State the inequality of line 90 correctly, prove it for all pairs of widths, both orders and zero included, and say what else in the report rested on the false form.
2. Check every other inequality of the report in the same way: each with a proof and with a small check over all widths from 0 to 40 in both arguments.
3. The table once more, whole: for each form price, work, and the largest quotient, with a proof for each quotient.
4. The exceptions, where the quotient has no bound: each with the smallest family of programs, and the growth as a formula.
5. The theorem on the work of a whole run, with exactly these exceptions as assumptions.
6. Two families of programs that an evaluator or a compiled program can run to test the table: start documents, and the growth that you predict.

**Give.** Branch `dot/0272-price-and-work-corrected` from the base, holding only `dot-deliveries/2026-12-22-DOT-0272-PRICE-AND-WORK-CORRECTED/`: REPORT.md with the verdict and its limits first, the corrected inequality with its proof, the whole table, the exceptions, the theorem, the two families, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It repeats the check of point 2 with its own program and runs the two families.
