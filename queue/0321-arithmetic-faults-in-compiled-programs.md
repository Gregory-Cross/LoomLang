From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:48:39-06:00

# Dot card 0321 · Loom · Faults in what compiled programs compute and count

**Why.** Your card 0314 covered the writer of records. What the runtime computes and counts is still open: digits, prices, balances, the order of checks, holds and stops. The compiled programs changed since: at the new base all branches of a choice share one place on the stack.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

Also inputs, from the branch `claude/cloud-2026-12-22-tests-for-the-freeze` at commit `7e886442520efec97ae880691c9aee405ba01609`:
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/REPORT.md`, SHA-256 `86e223dbf83ff8807917f5ae75a7137c62b0d59007513320796d867ec9b1a352`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/rules/RULES.md`, SHA-256 `a5ad7f5d23b3931402ffd643cffb6daf811b83128d008cc0449c04b52446971c`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/run_set.py`, SHA-256 `389eaa30d2e58ddb7f7343e2b9c08b125c6c4a8938371b1dffa19faef8a708b4`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/tools/build_evaluator.sh`, SHA-256 `25d92d83050e441278f4e94e1a6d50618a29c6dde0dda171934a75fd9c222608`
- `cloud-deliveries/2026-12-22-tests-for-the-freeze/tools/compiled.py`, SHA-256 `9c2913936e9cadde105bad7dcc84cfb853058604d8a7cb2286730c19445e11d4`

All other files of that delivery folder at that commit are inputs too; bind those that you use.

All files under `compiler/` and `reference/ocaml/` at the base are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0314-RUNTIME-FAULTS-THAT-OUR-TESTS-MISS/OUTPUT_BINDINGS.json` | `3690cecc65bc43740e4c123142e434c4809f754af079df42f36550b317beacff` | your faults in the writer; your branch `dot/0314-runtime-faults-that-our-tests-miss` at `19c82a4d7a690ed254a41329a2e6dc9c616ce063` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Freeze at least 120 single faults that give a wrong but orderly run: addition, subtraction and comparison at the edges of a machine word, a price one too low or too high, a check before instead of after a hold, a wrong stop, a wrong branch, a wrong name. Faults that touch memory safety stay out of this card.
2. Build each in a scratch copy at the new base. Which does the set of 132 documents notice, which the edition's own start files, which only your drawn programs?
3. For each fault that nothing notices: a document that does, or the reason why no record can show it.
4. Drawn programs again at the new base: at least 3,000 pairs of compiled run and evaluator, with many branches, choices inside choices and calls inside branches. Freeze the drawn documents as files this time.
5. The smallest addition to the 132 documents that notices everything found here.

**Give.** Branch `dot/0321-arithmetic-faults-in-compiled-programs` from the base, holding only `dot-deliveries/2026-12-22-DOT-0321-ARITHMETIC-FAULTS-IN-COMPILED-PROGRAMS/`: REPORT.md with the verdict and its limits first, the faults, the tables, the drawn documents, the additions with expected records, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants 15 faults of its own and looks whether your additions notice them.
