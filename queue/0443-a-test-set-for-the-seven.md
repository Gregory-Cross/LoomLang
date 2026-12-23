From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:23:33-06:00

# Dot card 0443 · Loom · A test set for the edition with seven operations

**Why.** You ran the evaluator with the seven operations: 4,000 of 4,000 records equal yours. And you found by 765 changed versions what a test set misses. Put the two together before the edition gets its own set, and not after.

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

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-seven` at commit `684e926cbba619805f453ceee8a32017825dc62f`:
- `cloud-deliveries/2026-12-23-review-of-seven/EXPECTATIONS.md`, SHA-256 `f06953cdc31d9583dcd2132c06f88b0398a5d248106d4b7288f2905275bc522e`
- `cloud-deliveries/2026-12-23-review-of-seven/REPORT.md`, SHA-256 `88368887f02b67227074fdd63586ad2b8ab5a3be24eeddc79c91bcb30ca1f7c0`
- `cloud-deliveries/2026-12-23-review-of-seven/patches/3-text.patch`, SHA-256 `f0bdaa79a107e557837cf0a4a7d96a424dd4f2665bb2f81682a1f3683776feaa`
- `cloud-deliveries/2026-12-23-review-of-seven/wide/expected.tsv`, SHA-256 `7831197dc1688cf3a3f260935672a782165fb8423c96fc8ca42d0825f412dcca`
- `cloud-deliveries/2026-12-23-review-of-seven/wide/starts.jsonl`, SHA-256 `853a3f67f4e91e7c3350d546a0a1896185833a6a93a566ce51944399ac60a365`

**The whole public repository at the commit of this card is an input**, cloned, not only the files of the table. Apply the patches to your own copy; that copy is yours to change.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/OUTPUT_BINDINGS.json` | `6f1108044aa3e4b9ec041e1a478417ad4ff0ee697537b6adab7bb21f43903d36` | the page of seven; your branch `dot/0430-the-page-of-seven-corrected` at `dcc7fe5c35646cfa5396b5797918d0c1270a3126` |
| `dot-deliveries/2026-12-23-DOT-0429-EXPECTED-RECORDS-FOR-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `a4b046ae60621ac03a27bd8b8dc7a5d6c131e59a88dc1e3d415e02373b68fe89` | expected records; your branch `dot/0429-expected-records-for-seven-operations` at `a318c913388775e9f0c26309e84611ec032b39da` |
| `dot-deliveries/2026-12-23-DOT-0436-SEVEN-OPERATIONS-REALLY-RUN/OUTPUT_BINDINGS.json` | `7e2810f75f34064418ffbc371114a5edee23a28876106b41ddb91a8d0e9c5162` | really run; your branch `dot/0436-seven-operations-really-run` at `76ebee87e88c47c9ae8957b9729cb2078962fd27` |
| `dot-deliveries/2026-12-23-DOT-0437-WHAT-A-WRONG-EVALUATOR-GETS-AWAY-WITH/OUTPUT_BINDINGS.json` | `7de1ac3bcb6ba7458fa2d869ac9cfa81becd0f7406ba141087249ee67c4b1694` | what a wrong evaluator gets away with; your branch `dot/0437-what-a-wrong-evaluator-gets-away-with` at `cdb3cf221ae89c67e33a7c231ca131458d131518` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Changed versions of an evaluator for the seven operations, by the rules of 0437: carries, borrows, the shift by zero and by more than the length, signs of an off-by-one, quotient digits, zero as each operand, digits read as ranges, prices at each border, numbers given to quotient, remainder and tuple, what is left at each stop.
2. From the starts that exist (580, 99 wide ones, your 2,000) and new ones: as few documents as possible that notice every version that can be noticed. The rest with its reason.
3. For each sentence of the page that is new: the document that tests it, or why none can.
4. The records from your page-only evaluator, from the patched one, and where they are small ten by hand.
5. The price of and, or and xor isn't decided (R+1 or 2(max+1) steps). Mark every document whose record depends on it, and keep both records.
6. Twenty faults invented by somebody who hasn't seen your rules: how many does the set miss?
7. The set in the form of the one of edition 3 (documents, records, sentences), so that its runner takes it.

**Give.** Branch `dot/0443-a-test-set-for-the-seven` from the base, holding only `dot-deliveries/2026-12-23-DOT-0443-A-TEST-SET-FOR-THE-SEVEN/`: REPORT.md with the verdict and its limits first, the versions, the set, the table of sentences, the honest measure, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It invents the twenty faults.
