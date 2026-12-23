From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T00:23:45-06:00

# Dot card 0326 · Loom · Your 185 faults against the 132 tests, and the runner repaired

**Why.** Your review found that the runner of the test set can pass wrongly in four ways, and it left your own 185 faults open. Both decide whether edition 3 can be frozen with this set.

Also inputs, from the branch `claude/cloud-2026-12-22-tests-for-the-freeze` at commit `7e886442520efec97ae880691c9aee405ba01609`:
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/REPORT.md`, SHA-256 `86e223dbf83ff8807917f5ae75a7137c62b0d59007513320796d867ec9b1a352`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/rules/RULES.md`, SHA-256 `a5ad7f5d23b3931402ffd643cffb6daf811b83128d008cc0449c04b52446971c`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/run_set.py`, SHA-256 `389eaa30d2e58ddb7f7343e2b9c08b125c6c4a8938371b1dffa19faef8a708b4`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/tools/build_evaluator.sh`, SHA-256 `25d92d83050e441278f4e94e1a6d50618a29c6dde0dda171934a75fd9c222608`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/tools/compiled.py`, SHA-256 `9c2913936e9cadde105bad7dcc84cfb853058604d8a7cb2286730c19445e11d4`

All other files of that delivery folder at that commit are inputs too; bind those that you use.

All files under `reference/ocaml/` at the base are inputs.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0304-FAULTS-THAT-OUR-TESTS-MISS/OUTPUT_BINDINGS.json` | `691723203d9d295d7fbbac1de932e1f0248b890aafc588b775efa535d8274f15` | your 185 faults and 52 documents; your branch `dot/0304-faults-that-our-tests-miss` at `dc8b2a647f93c895699a21bd10d88d8047c2d4e3` |
| `dot-deliveries/2026-12-22-DOT-0320-REVIEW-OF-THE-TEST-SET-FOR-THE-FREEZE/OUTPUT_BINDINGS.json` | `96c18415dbe5d5eccee567b587e2aa0bbc8d5e9665b7e0288bb54f4c7967b516` | your review; your branch `dot/0320-review-of-the-test-set-for-the-freeze` at `68b4c810f4c696aece40357c61d1f16a4ae36419` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Build the 185 variants of the evaluator in scratch copies and run the 132 documents on each. Freeze first which ones you expect to be missed. A table: fault, first document that notices it, by which line.
2. Faults that the set misses and your 52 documents notice: the fewest documents that must be added. Are any of the 132 then no longer needed? Don't drop one that alone tests a sentence.
3. The runner once more: your repair as a small patch, plus a control for each way to pass wrongly. Look for a fifth and a sixth way: a wrong number of runs, a document twice, an old program under a new name, an exit code that nobody reads.
4. A run must say how many documents, observers and endings it looked at, by kind, and compare that with numbers written down in the set.
5. Leave the sentence list as it is: the pages change once more before the freeze, and the list is bound to them then.

**Give.** Branch `dot/0326-your-185-faults-against-the-132-tests` from the base, holding only `dot-deliveries/2026-12-23-DOT-0326-YOUR-185-FAULTS-AGAINST-THE-132-TESTS/`: REPORT.md with the verdict and its limits first, the table, the added documents with expected records, the runner's patch with its controls, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants ten faults of its own in the runner and the evaluator.
