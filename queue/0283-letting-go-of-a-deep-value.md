From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:41:48-06:00

# Dot card 0283 · Loom · Letting go of a deep value: stack, time and proof

**Why.** When the last owner of a value goes, the runtime frees it and everything that only it held. A value can be a chain of a million tuples. Does the freeing need stack in proportion to the depth? Does one step then take time without a bound?

**Goal.** A proof about the runtime as it is, and a better way if one is needed.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/runtime/a1.h` | `3419332e24c808da6fb13d9f24c2227513692fdf593aeeb9ae49356dbaf553b8` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `c2b975a18f069ac5b5fb5aa4da07689e554c1b3cdab2879e56f5384c2d67251f` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4` | LoomLang at the base |
| `compiler/m2/runtime/a1_case.h` | `1b496572b09542a819689ea5173c7acf7b72888d20c939aeecf64e88ceaa51d3` | LoomLang at the base |
| `compiler/m2/runtime/a1_analysis.h` | `e73d1d044a7d933cb44a0d54ac2315c36a488f8006a0ee0e92c7802aa0c8695d` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `88db1411fe9cb2b9d4b3c12a7aa716ec8c94c083f72241d29110f66632565eac` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Find every place where a value is let go, and the function that does it. How does it walk: by recursion, by a list threaded through the dead values, or otherwise? Quote the lines.
2. Prove or refute: the walk frees each value exactly once, frees no value that still has an owner, and needs a fixed amount of stack.
3. The time of a single step of the run as a function of what dies in it, and the smallest family of programs where one step frees n values. Is this work paid for anywhere? Compare the total over a whole run with the total price.
4. Two other ways, such as freeing at most k values in each step: what stays in memory meanwhile, and does any promise about memory change? Would the record change?
5. A small C text for the best way, if it isn't today's, with a proof and a test by a model in Python: random shapes with shared parts, a chain of 100,000, a wide tuple, all small shapes up to seven values.
6. Five faults planted in the model, each noticed.

**Give.** Branch `dot/0283-letting-go-of-a-deep-value` from the base, holding only `dot-deliveries/2026-12-22-DOT-0283-LETTING-GO-OF-A-DEEP-VALUE/`: REPORT.md with the verdict and its limits first, the proof with the quoted lines, the families, the comparison, the model and its log, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the proof against the runtime and runs the deep chain on a compiled program.
