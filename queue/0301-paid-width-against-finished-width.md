From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:40:58-06:00

# Dot card 0301 · Loom · A check in the runtime: the finished number has the width that was paid

**Why.** Before an addition or a subtraction is paid for, a first pass finds the width of the result; after the payment a second pass writes the digits. If the first pass were one too high, the program would pay a wrong price, and nothing in the runtime would notice. Your proofs say that this can't happen; a cheap check would also protect a later change.

**Goal.** The check as a patch with its proof and its cost.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/runtime/a1.h` | `3419332e24c808da6fb13d9f24c2227513692fdf593aeeb9ae49356dbaf553b8` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `c2b975a18f069ac5b5fb5aa4da07689e554c1b3cdab2879e56f5384c2d67251f` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `88db1411fe9cb2b9d4b3c12a7aa716ec8c94c083f72241d29110f66632565eac` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0236-EXACT-ARITHMETIC-OF-THE-RUNTIME/REPORT.md` | `b8aa941bf8e015f6a8b87bd638fe20979a9533f69f5bfb927bafa9cb59afc2f8` | your proofs about the arithmetic; your branch `dot/0236-exact-arithmetic-of-the-runtime` at `ae9fb7c12c4aecb9ee3e3c9c4721e784fcdf9bc6` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Where the width is found, where it is paid for, where the digits are written: functions and lines, for add and sub, and every other operation that has the same two passes.
2. The check: where it stands, what it compares, and what happens if it fails. It must be a fault of the runtime, never an ending of the program, and nothing may be published before it.
3. Proof that it never fails with the present code, and that it notices every error of the first pass that changes the price.
4. What it doesn't notice.
5. The patch in the style of the files; its cost in operations for each event; does it change a single byte of any record?
6. The same idea for comparison: does the number of digits that was paid agree with the number that was read?
7. Ten planted faults in a Python model of both passes: which are noticed by the check, which by the final comparison only, which by nothing?

**Give.** Branch `dot/0301-paid-width-against-finished-width` from the base, holding only `dot-deliveries/2026-12-22-DOT-0301-PAID-WIDTH-AGAINST-FINISHED-WIDTH/`: REPORT.md with the verdict and its limits first, the list of places, the patch, the proofs, the model with its faults, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It applies the patch, plants the faults in the C text and measures the cost.
