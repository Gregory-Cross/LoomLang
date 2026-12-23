From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:44:09-06:00

# Dot card 0385 · Loom · Third reader of the test set: the last patch

**Why.** Edition 3 gets a set of tests that decides for everybody whether an evaluator is right. Two reviewers in a row returned it, each time with a patch, each time because a plain mistake passed. The last patch has had no reader but its author. You are the third pair of eyes. The set lies at commit `6f4992a` on the branch `claude/cloud-2026-12-23-one-test-set`; on it come first `set.patch`, then `second.patch`, from the root of the repository.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-the-test-set` at commit `2d6d4a94176a9c627290c531f2e7fd5bc259abb8`:
- `cloud-deliveries/2026-12-23-review-of-the-test-set/REPORT.md`, SHA-256 `b21d74053904c5248ad350b458ac171e57e204b42b8cd7b4429b4bad4cd32d7d`
- `cloud-deliveries/2026-12-23-review-of-the-test-set/patch/set.patch`, SHA-256 `9f9efc87f44372be2d2ada6bdee9fb36e768abc7aabd69f2fd0ffd4b490e82a5`

Also inputs, from the branch `claude/cloud-2026-12-23-repaired-set-review` at commit `afacb144b424f35b9e3ea525f336cca225d559c5`:
- `cloud-deliveries/2026-12-23-repaired-set-review/1-records/SILENT-MEMBERS.md`, SHA-256 `4d1f0efdd845077f3ee55684d1e8598717eef484d5b7e48332c89efc29b92857`
- `cloud-deliveries/2026-12-23-repaired-set-review/2-refusals/TABLE.md`, SHA-256 `314d1acbe29634f3e34cb16ac1a0ce9cc4679314d106bb675961da5e18379ba4`
- `cloud-deliveries/2026-12-23-repaired-set-review/4-sealing/trial-2-names.patch`, SHA-256 `22ab2afd46d731ffee987f6b0310087dfa9ee96e35662ed3d380b8ee4e8efd32`
- `cloud-deliveries/2026-12-23-repaired-set-review/REPORT.md`, SHA-256 `084a6feeedb321dc8805e2a5f4f0a7c8038e98735cd6298dccddb8407ef4bc33`
- `cloud-deliveries/2026-12-23-repaired-set-review/patch/second.patch`, SHA-256 `43b3fbb562bee6ca825aec0a3c4d7f09c5a29a0c33242ef1b99bd8196e23fab0`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0383-EVERY-SMALL-PROGRAM/OUTPUT_BINDINGS.json` | `15517f05f42408bb4abaf550eb40f3539b1a62e436a7d38d0723c6569b724924` | every small program; your branch `dot/0383-every-small-program` at `128c204e9c5124e555c4867bcdd38da670093010` |
| `dot-deliveries/2026-12-23-DOT-0366-WORDS-OF-THE-RECORD-AS-NAMES/OUTPUT_BINDINGS.json` | `f1d884c01917aeae44fa1e76f843b64239560c2500168d0222fdd8bb76e35e64` | words of the record as names; your branch `dot/0366-words-of-the-record-as-names` at `de3e6bfa67ba934f76d92bc1070fc7a375a99d60` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Build the patched set yourself. Is its seal the one that the report names? Does the reference evaluator pass?
2. The new lines of `run.py` and the whole of `seal.py`, as source: can a wrong answer get PASS, can a damaged set be sealed without a word, does it ever hang?
3. The 22 new documents: work out each answer from the page before you open the stored one.
4. Thirty faults of your own in the evaluator, thought up before you read any list of faults. Aim where both reviewers didn't: use your programs up to size four, your rules, your record words. How many pass unseen? The smallest document for each of those.
5. Which kinds of fault can no set of this form ever see? Say it in five lines for the README.
6. PASS, PASS WITH NITS, or RETURN. Corrections as a third patch, small. Would you freeze with it?

**Give.** Branch `dot/0385-third-reader-of-the-test-set` from the base, holding only `dot-deliveries/2026-12-23-DOT-0385-THIRD-READER-OF-THE-TEST-SET/`: REPORT.md with the verdict and its limits first, the build, the notes on the source, the faults, the verdict, the patch, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants five faults of its own and applies the patches to a fresh copy.
