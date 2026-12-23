From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:23:12-06:00

# Dot card 0420 · Loom · The digit algorithms step by step, with their prices

**Why.** Your Lean text proves that the seven algorithms give the right numbers. You say yourself what is missing: the steps are counted by formulas beside the algorithms and not by the algorithms, and the product goes through rows where the C code goes through columns. That gap is the interesting part.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-prices` at commit `3b0dbac928b7ad7c5ebb9077a3fceeba446f59eb`:
- `cloud-deliveries/2026-12-23-review-of-prices/0389-prices/OWN-SCHEDULE.md`, SHA-256 `c7c262fe94b5289e027c8d62edb21869c9bf5ec6c3eefc06cfbb01604e99690f`
- `cloud-deliveries/2026-12-23-review-of-prices/OWNER.md`, SHA-256 `2a901528a3a298537b62998b991bd20e2b00bb88f4151ddcf9752912dc599fcb`
- `cloud-deliveries/2026-12-23-review-of-prices/REPORT.md`, SHA-256 `f863061981eb9ce67862acf90a7ef09a28dfbbf93b8a5b5a5fd21cd6c35f9578`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

This is a large card. Deliver it in parts if you like, each part finished: bitwise and shifts, product, division.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0416-DIGIT-ALGORITHMS-PROVED/OUTPUT_BINDINGS.json` | `df91ecbc3389cd058a48ade98a9062df3cac6b41d9a5400bb610f1a1a26e36fb` | the seven algorithms in Lean; your branch `dot/0416-digit-algorithms-proved` at `82433860409b398f7415fd80b52cbc88d5db2c5a` |
| `dot-deliveries/2026-12-23-DOT-0407-SEVEN-OPERATIONS-IN-C/OUTPUT_BINDINGS.json` | `d3443f11b4b1dca9b1ec47021f9aa5713c2a0051d70e8305eb9d8217469f0898` | the operations in C; your branch `dot/0407-seven-operations-in-c` at `365d1ee20021835cc3d274e1331b7a47522ca726` |
| `dot-deliveries/2026-12-22-DOT-0293-A-FAIR-PRICE-FOR-DIVISION/OUTPUT_BINDINGS.json` | `4e8268d5443ae18e124f5f7e980d52f4bae756936b4062edd048fc7ca2f483de` | what a division costs; your branch `dot/0293-a-fair-price-for-division` at `7c72695f0519a164db9ea9bb6ac30fa484bcfdc9` |
| `dot-deliveries/2026-12-23-DOT-0401-FIVE-RESULTS-AFTER-THE-PRICE-REVIEW/OUTPUT_BINDINGS.json` | `9552bd71a9c8f770fcef09fcc6ecaa0c4ffef3be3ec466b8ec1980e35ec7222b` | prices after the review; your branch `dot/0401-five-results-after-the-price-review` at `403b37a742d368e20c93a0bc4e5cc209b1d9a411` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. For each operation a function in Lean that does one step after the other, in the order of the C code, and gives back the result and the number of steps that it really made. Equality with your proved functions as a theorem.
2. The number of steps is at most the price's part for steps, for all operands. Where it is equal, prove equality. The price formulas as definitions of their own, so that a reader can hold them beside the page.
3. The room: at no step is more in use than was reserved.
4. For and, or and xor both prices: 2(max+1) and R+1. Is the second enough for every pair? A theorem or the smallest pair against it.
5. The short division, the division by zero and the shift by a number larger than any length: each as its own case.
6. What still separates this from the C code? A table, line by line: proved, by reading, not covered.
7. Three wrong versions, for each the theorem that fails.

**Give.** Branch `dot/0420-steps-and-prices-proved` from the base, holding only `dot-deliveries/2026-12-23-DOT-0420-STEPS-AND-PRICES-PROVED/`: REPORT.md with the verdict and its limits first, the Lean files, the theorems about prices, the table, the wrong versions, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads only the statements about prices and compares them with the page of prices.
