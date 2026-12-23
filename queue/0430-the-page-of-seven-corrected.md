From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T10:02:56-06:00

# Dot card 0430 · Loom · The page of the seven operations, corrected

**Why.** All 80 records of your page's 40 starts are equal, byte for byte, to those of the evaluator that another session built at the same time. So tables, prices and members are right. Its prose has four false statements and seven unclear ones; the list is in page/PAGE.md below. Meanwhile the page of edition 3 got nine new places that say where each member stands.

Also inputs, from the branch `claude/cloud-2026-12-23-seven-in-todays-evaluator` at commit `03895b49a7f7d1fce3852343652f7af0dd1116ab`:
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `4057a324cfd209f026dbd5ab7765d484c2ccead3db97ff5dbc89d533c7178e25`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/REPORT.md`, SHA-256 `204d451088e6a25da4f44e25dc617752267e67c77e1f75c5b218e01b7692ef5f`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/blind/NOTES.md`, SHA-256 `002885def452a824d6c3a6fe283851708c928efd64aec4679e2cb0290d361277`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/page/PAGE.md`, SHA-256 `5706976a898b0ed89068a68417e86a8d983c858f73e3245760a4ed79372fe800`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-bitwise.patch`, SHA-256 `6d289ce4ee14c52e13540a76384f926582f2d0a2ae832af88544228e50c93974`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-pins.patch`, SHA-256 `ff7c6901f808f7008607530f8cbd080793c3f9cbfc9207765a6aff907f4840c5`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `3017b91bbff46b118b3d34902b0c52da64c25bfc2af872d4e2c6c4e3fd0f59cb`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-pins.patch`, SHA-256 `28d8c972c9f04a4cad19bd815d29ea25b080f6251bebc6aad8d49fa9478aede7`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0415-THE-PAGE-OF-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `7cc2aa2ee5e794b57cf5f4b62faf6874e2acb37f7f6bcc33903ccc01a0d62f9a` | your page; your branch `dot/0415-the-page-of-seven-operations` at `bea6a308e66fb3feb322e9e31d8fbe7c5955daca` |
| `dot-deliveries/2026-12-23-DOT-0410-YOUR-EVALUATOR-AND-THE-TEST-SET/OUTPUT_BINDINGS.json` | `ca7956bfa40ef794ec6eba39cca6ffd85767ee6713253a0fa20f4c2ac6faf8af` | DOUBTS.md; your branch `dot/0410-your-evaluator-and-the-test-set` at `d7c5ca27332b748b2d8f2639b7ba970095499c2b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The corrections, each checked against the evaluator's records and the owner's decisions, not taken over blindly. Where the reviewer is wrong, say so.
2. The page on top of today's edition 3: its new sentences hold for the new operations, too, or an exception is said.
3. The order of the values of a division: quotient, remainder, tuple. The owner hasn't decided it. Take it out of what is called decided, give the reason for it and the best one against.
4. CHANGES.md: every sentence of edition 3 and of the evaluator's pages that changes, old and new beside each other.
5. The same test as before on edition 3: a fresh reader with your page only writes the records for ten starts. Where did he hesitate? Every such place is settled before you deliver.
6. A list of everything on the page that still waits for the owner, with what changes on a no.

**Give.** Branch `dot/0430-the-page-of-seven-corrected` from the base, holding only `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/`: REPORT.md with the verdict and its limits first, the page, CHANGES.md, the reader's hesitations, the list, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes three sentences at random and looks for a second reading.
