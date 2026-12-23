From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:23:37-06:00

# Dot card 0444 · Loom · A hundred digits, each with a proof

**Why.** Numbers like the square root of two, pi or the logarithm of two are quoted to a hundred digits, and hardly anybody can say why the last one is right. With exact whole numbers a program can hold a lower and an upper bound at every step and end with digits that are proved. That is what a language with exact prices is for.

Also inputs, from the branch `claude/cloud-2026-12-23-seven-in-todays-evaluator` at commit `03895b49a7f7d1fce3852343652f7af0dd1116ab`:
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `4057a324cfd209f026dbd5ab7765d484c2ccead3db97ff5dbc89d533c7178e25`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/REPORT.md`, SHA-256 `204d451088e6a25da4f44e25dc617752267e67c77e1f75c5b218e01b7692ef5f`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/blind/NOTES.md`, SHA-256 `002885def452a824d6c3a6fe283851708c928efd64aec4679e2cb0290d361277`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/checks/build.py`, SHA-256 `56c00cbfa272db0aa3a978e2940604a4542242fe4603a8a550bc9ddcc4a8c045`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/page/PAGE.md`, SHA-256 `5706976a898b0ed89068a68417e86a8d983c858f73e3245760a4ed79372fe800`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-bitwise.patch`, SHA-256 `6d289ce4ee14c52e13540a76384f926582f2d0a2ae832af88544228e50c93974`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-pins.patch`, SHA-256 `ff7c6901f808f7008607530f8cbd080793c3f9cbfc9207765a6aff907f4840c5`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `3017b91bbff46b118b3d34902b0c52da64c25bfc2af872d4e2c6c4e3fd0f59cb`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-pins.patch`, SHA-256 `28d8c972c9f04a4cad19bd815d29ea25b080f6251bebc6aad8d49fa9478aede7`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/starts/expected.tsv`, SHA-256 `98f8058c8291e238448bb895d281f8b4739968b6c1e802faf6f33c9b7c4974f8`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/starts/starts.jsonl`, SHA-256 `a48bfb44ef796b0059ada2469b2cafc478386de7415541b3305d822eb6d09d78`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Whole numbers only; no rounding that isn't accounted for.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `3382ff9b79ee66e0057f1f651ccd7ce66472d8cca356c8fe06f52cfc469025cb` | certificates with seven operations; your branch `dot/0435-certificates-with-seven-operations` at `68834391e34473910a7ff073ab7bd3d10717d73d` |
| `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/OUTPUT_BINDINGS.json` | `6f1108044aa3e4b9ec041e1a478417ad4ff0ee697537b6adab7bb21f43903d36` | the page of seven; your branch `dot/0430-the-page-of-seven-corrected` at `dcc7fe5c35646cfa5396b5797918d0c1270a3126` |
| `dot-deliveries/2026-12-23-DOT-0429-EXPECTED-RECORDS-FOR-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `a4b046ae60621ac03a27bd8b8dc7a5d6c131e59a88dc1e3d415e02373b68fe89` | your model with prices; your branch `dot/0429-expected-records-for-seven-operations` at `a318c913388775e9f0c26309e84611ec032b39da` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A small library in the language with seven operations: fractions, and intervals with whole-number ends over a power of two. The rule for each operation, with the proof that the true value stays inside.
2. Square roots, pi, the logarithm of two, e, and one number of your choice about which something is really asked: 100 digits each, with the proof on paper that the program's bounds hold and the program's answer that lower and upper agree in all printed digits.
3. The digits against a second source.
4. Prices: exact or as a bound, by the number of digits; measured for 25, 50, 100, 200. Where does the price go?
5. A short certificate: which part can be computed outside and only checked in Loom? How much cheaper?
6. An example where the last digit can't be decided from the bounds, and what the program then says.
7. One page for a mathematician: what is proved, by whom, and what one still has to believe.

**Give.** Branch `dot/0444-a-hundred-digits-with-a-proof` from the base, holding only `dot-deliveries/2026-12-23-DOT-0444-A-HUNDRED-DIGITS-WITH-A-PROOF/`: REPORT.md with the verdict and its limits first, the library with proofs, the numbers, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes the square root program, widens one bound by hand, and says what the end of the run then proves.
