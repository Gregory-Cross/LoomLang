From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:23:33-06:00

# Dot card 0358 · Loom · Second reader: three repairs of the text on live memory

**Why.** A review of the limit on live memory returned the proofs and the patch and wrote three repairs: for the text, for the evaluator and for the proofs. The reviewer is now their author, so somebody else must read them. You know the text, since you wrote an evaluator from it.

Also inputs, from the branch `claude/cloud-2026-12-23-limit-on-live-memory` at commit `9c00687243c488e8f996f56f21b7dde300a44c1e`:
- `cloud-deliveries/2026-12-23-limit-on-live-memory/REPORT.md`, SHA-256 `8f17a0e0115757cbd936b7569419972d1fa1d32d499fe3660d95bc979a9a1a80`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/patches/1-live-limit.patch`, SHA-256 `dbd2baeab474b1c51df08d29b5df9d7640f2565d31f8495e3ee7f64461542360`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/patches/2-pins.patch`, SHA-256 `cd4ab721f38da25d9b3a981b5a6c413c8f906c6428f03571fc419f0af8ff6473`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/second/NOTES.md`, SHA-256 `fe1b6f230aec73c3a10e3eb74e9c834c59bff178e2c67ab2c267bbe49e315b92`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/second/TEXT-AS-READ.md`, SHA-256 `12fad9633fa1b175cfd92a527af25f4d72265f17feb1a9c4d1744c23cf9672a1`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/DEFINITIONS.md`, SHA-256 `2f85750852632b0dcf841a8ace439371483e82bb39ec3f97d62f8c8413d4b26a`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/EDITION.md`, SHA-256 `1627c140305227668b05d5e31a4f4d70dedbd27a368aa13d243269c0b37f7e4b`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/EXAMPLES.md`, SHA-256 `98e58bd0f21f84e4d590e3b4ffd9422ade3192812430ee48c9d470cd5a343886`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/OWNER-CHOICES.md`, SHA-256 `3e4301af2b92a1f6aa1eac160d64f55d430f66b4c35823175698878eff5d6363`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/PROOFS.md`, SHA-256 `b222f1d6b74852dd04cb4ea142a6352b295d78e6b11c807a3982d12f9f6ce548`
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/RUNTIME.md`, SHA-256 `ce41f1e4c9b2a6e7243d2fb07345a3705f47767da15f7b629fa18012a7917c3d`

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-live-memory` at commit `0c59dc54e8411e14c019147d8d9c4a9d89ffbbae`:
- `cloud-deliveries/2026-12-23-review-of-live-memory/EXPECTED.md`, SHA-256 `46ecc3dfe6e5a21e5c3b04227f0f06f83905568ea814909af245fea8ffd9dd16`
- `cloud-deliveries/2026-12-23-review-of-live-memory/REPORT.md`, SHA-256 `fdebf3ef6a44c3bc5fe72703f40b5bc93b27812209ab88fda5d19a00b81d6223`
- `cloud-deliveries/2026-12-23-review-of-live-memory/counter/COUNTER.md`, SHA-256 `d27c5e87db326657cfdd46e2270bbe543ad50bec2f0cf327c824b0d8d42c1dbc`
- `cloud-deliveries/2026-12-23-review-of-live-memory/counter/FIT.md`, SHA-256 `4fc668a184a0aaa787e2f8ce1160671692a9cad6468db55538095411c0061787`
- `cloud-deliveries/2026-12-23-review-of-live-memory/definition/DEFINITION.md`, SHA-256 `488d3122cd0d8f6da5303de196f6407d9fa6716c37d15c5b8d3db5cc51a0af4e`
- `cloud-deliveries/2026-12-23-review-of-live-memory/patch/PATCH.md`, SHA-256 `c15dbe349acc34d53a3a73c960b9a2d3fc1c7150e0398af23da9a2982bbb308d`
- `cloud-deliveries/2026-12-23-review-of-live-memory/patches/1-text.patch`, SHA-256 `db5c1f204321997b70947a7931e0b48e144d8ea1625b67766cdf5d22ade17b14`
- `cloud-deliveries/2026-12-23-review-of-live-memory/patches/2-room-once.patch`, SHA-256 `480d7f227c3cb2953f88c798dae14be645c6d6637a643ba8b29802964416f1f8`
- `cloud-deliveries/2026-12-23-review-of-live-memory/patches/3-proofs.patch`, SHA-256 `bd65f28319b1bf1a6233dbde0e54f3c90641a53a3bcbc2bed3249152872476b3`
- `cloud-deliveries/2026-12-23-review-of-live-memory/places/PLACES.md`, SHA-256 `513ae2467b70eb9eccc5f56d14e0d3692c587f31dbaa5eaa8fc4875a04887372`
- `cloud-deliveries/2026-12-23-review-of-live-memory/proofs/PROOFS-REVIEW.md`, SHA-256 `e699c83c6e6f367233d845ec05911beb0dac7f3817dbd70c6000ef4cd61fd008`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY/OUTPUT_BINDINGS.json` | `56cfb44a9223d1f4f74198c15886e983df29b4f412d48c4312e7b3a8b44901ee` | your evaluator from the text on live memory; your branch `dot/0344-an-evaluator-from-the-text-on-live-memory` at `06cf409ff61289eb59f84f37b25bf1b4c5ceb60b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read the text with its repair as if for the first time. Does it still say what your evaluator does? The review rejects your ten sentences and says that three would make the text wrong: are they right? Give the program that decides.
2. The five open places that you had missed: is each really open in the old text, and closed in the new one?
3. The repair of the evaluator: read each line; build the evaluator on your machine without it and with it. The same answers on your 30 starts and on 1,000 programs that you draw? A program with many shared sites: does the time now grow evenly? What is the worst program that you can find?
4. The repair of the proofs, line by line; try to break each statement with the smallest program.
5. For each repair: PASS, PASS WITH NITS or RETURN, with the exact fault.

**Give.** Branch `dot/0358-second-reader-for-three-patches` from the base, holding only `dot-deliveries/2026-12-23-DOT-0358-SECOND-READER-FOR-THREE-PATCHES/`: REPORT.md with the verdict and its limits first, the three verdicts, the runs, the worst program, corrections as patches, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the repair of the proofs apart from you.
