From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T10:25:07-06:00

# Dot card 0435 · Loom · What the seven operations buy

**Why.** A stranger may say of our shelf: seven is prime, a triangle is planar, any computer algebra system does that at once. With product and division as single steps, certificates of a size that somebody cares about come within reach. Before the edition is fixed we want to know whether that is true.

Also inputs, from the branch `claude/cloud-2026-12-23-seven-in-todays-evaluator` at commit `03895b49a7f7d1fce3852343652f7af0dd1116ab`:
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `4057a324cfd209f026dbd5ab7765d484c2ccead3db97ff5dbc89d533c7178e25`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/REPORT.md`, SHA-256 `204d451088e6a25da4f44e25dc617752267e67c77e1f75c5b218e01b7692ef5f`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/blind/NOTES.md`, SHA-256 `002885def452a824d6c3a6fe283851708c928efd64aec4679e2cb0290d361277`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/page/PAGE.md`, SHA-256 `5706976a898b0ed89068a68417e86a8d983c858f73e3245760a4ed79372fe800`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-bitwise.patch`, SHA-256 `6d289ce4ee14c52e13540a76384f926582f2d0a2ae832af88544228e50c93974`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-pins.patch`, SHA-256 `ff7c6901f808f7008607530f8cbd080793c3f9cbfc9207765a6aff907f4840c5`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `3017b91bbff46b118b3d34902b0c52da64c25bfc2af872d4e2c6c4e3fd0f59cb`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-pins.patch`, SHA-256 `28d8c972c9f04a4cad19bd815d29ea25b080f6251bebc6aad8d49fa9478aede7`

Also inputs, from the branch `claude/cloud-2026-12-23-seven-in-compiled-programs` at commit `55edd0afce07fd2cb2bf0121d8ad3a48de7b9367`:
- `cloud-deliveries/2026-12-23-seven-in-compiled-programs/DIVISION.md`, SHA-256 `2303843497293a4e7478d6f9ede7f2e9d93d48cf970f07813044a80a1a19ed2a`
- `cloud-deliveries/2026-12-23-seven-in-compiled-programs/REPORT.md`, SHA-256 `874fc512f476f462bb89a9a66ac5309a72ab2b9398e05436ef762c3a483119d6`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

You may build the evaluator with these patches. They have no independent review yet; so compare each answer with a second way.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | your shelf; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0423-LARGE-CERTIFICATES/OUTPUT_BINDINGS.json` | `a8415dd65bd8258da1a567e5828a00274af8d685f06d777cb18367f975a14471` | large certificates; your branch `dot/0423-large-certificates` at `9e28450e19cc87d76bed16bf530ae201a5fcafa7` |
| `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/OUTPUT_BINDINGS.json` | `6f1108044aa3e4b9ec041e1a478417ad4ff0ee697537b6adab7bb21f43903d36` | the corrected page; your branch `dot/0430-the-page-of-seven-corrected` at `dcc7fe5c35646cfa5396b5797918d0c1270a3126` |
| `dot-deliveries/2026-12-23-DOT-0429-EXPECTED-RECORDS-FOR-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `a4b046ae60621ac03a27bd8b8dc7a5d6c131e59a88dc1e3d415e02373b68fe89` | expected records; your branch `dot/0429-expected-records-for-seven-operations` at `a318c913388775e9f0c26309e84611ec032b39da` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Five kinds of statement where a short proof is hard to find and easy to check: a prime of 50, 100 and 200 digits; a product of large matrices; an identity of polynomials; a factorization; one of your choice for which people really want a certificate. Known methods with their sources.
2. For each the checking program in the new language, as short as it can be read, with what an accepted certificate says and what a rejected one doesn't.
3. Answer, price, number of steps, length of the record, time. The same in edition 3 where that is possible at all.
4. Where is the wall now? Name what breaks first for each.
5. Which prices look wrong from a user's side, so that people would write strange programs to save? The smallest example.
6. What was missing in the language? At most three things.
7. One page for a mathematician: what one can check today that one couldn't yesterday, and why not simply trust the usual systems. No praise.

**Give.** Branch `dot/0435-certificates-with-seven-operations` from the base, holding only `dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS/`: REPORT.md with the verdict and its limits first, the programs, the table, the walls, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets one certificate with one digit changed and one right one, and must tell them apart with the program only.
