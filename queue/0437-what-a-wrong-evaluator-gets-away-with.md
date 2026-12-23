From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T10:43:31-06:00

# Dot card 0437 · Loom · What a wrong evaluator gets away with

**Why.** Edition 3 has a test set of 434 documents. A reader changed an evaluator in 42 ways, among them numbers cut to 32, 53 or 64 bits, counters of 16 bits, names compared without case; 23 of these passed. Three of them can't show in any answer, the rest can. The set of edition 3 stays as it is. The next edition's set should do better, and for that we need to know what kinds of fault such sets miss.

Also inputs, from the branch `claude/cloud-2026-12-23-whole-test-set` at commit `c9f530b5fa4059c8a2bf8444db8f6c986948a46d`:
- `cloud-deliveries/2026-12-23-whole-test-set/README.md`, SHA-256 `c41a55863e8529616ab8c1b0bd14c4fa8573d1511d1b820b2f0a95eccc537ae0`
- `cloud-deliveries/2026-12-23-whole-test-set/REPORT.md`, SHA-256 `81c701b919d2fd52b95bd33a8d3f2d09f19192c1f9b9bd9c3b157c26dd8202f9`
- `cloud-deliveries/2026-12-23-whole-test-set/SEAL.txt`, SHA-256 `0325066f8c3ec617d6478aed052447ea9f3e9012f9604ce1270327a2ca84c5a4`
- `cloud-deliveries/2026-12-23-whole-test-set/set/README.md`, SHA-256 `da19e7d1b0f6e26ef5a86446b95c1871612884d71272f6db1d9dbde7e417c166`
- `cloud-deliveries/2026-12-23-whole-test-set/set/cases.py`, SHA-256 `eb009aae66d98c0835bafbec1da6da4be10aec7708cc246678061d4262e203ae`
- `cloud-deliveries/2026-12-23-whole-test-set/set/compiled.json`, SHA-256 `18f265ec532c70228bec113f7c90cd5bbd43166f06258c9a2c4cfb5b3a8c1515`
- `cloud-deliveries/2026-12-23-whole-test-set/set/expected.jsonl`, SHA-256 `571c856490a371ee50841aa96fbfabf4468c4ec1ca789da95c26275fdb43d948`
- `cloud-deliveries/2026-12-23-whole-test-set/set/linux/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-23-whole-test-set/set/linux/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`
- `cloud-deliveries/2026-12-23-whole-test-set/set/open.json`, SHA-256 `39778e48c2a10b69de3a2705becb3ac3d7dad117ed3edbca32e3e88f15056df7`
- `cloud-deliveries/2026-12-23-whole-test-set/set/records.jsonl.gz`, SHA-256 `3fb0916a8bcf5f24f1f45e47af0e822fecc58093ba1aecf0003469261bf5232d`
- `cloud-deliveries/2026-12-23-whole-test-set/set/run.py`, SHA-256 `2c51e56a5e147113c37c1c85e79914e0aa5c7f438080a53e39a65ca20e228586`
- `cloud-deliveries/2026-12-23-whole-test-set/set/seal.py`, SHA-256 `90499d275504c1e188beb9b279d1b62ef9952788783bb843059ab5fbcb3e6d32`
- `cloud-deliveries/2026-12-23-whole-test-set/set/sentences.jsonl`, SHA-256 `90c39a002367793efd94fd26d4f90fd2e886c94203cd2e42ef12a871fdb2a951`
- `cloud-deliveries/2026-12-23-whole-test-set/set/sentences.py`, SHA-256 `b2165fd71622e356a6d5319dfb259f7dce5f19e516572daa0cede41c4dd597f4`
- `cloud-deliveries/2026-12-23-whole-test-set/set/set.json`, SHA-256 `4aee2584e56218d4030e1cae46ee9e7ef7180d8085933a90537e432d32151b64`

Also inputs, from the branch `claude/cloud-2026-12-23-final-reader-of-the-set` at commit `5aa102ca74f3b8786936e6dc815ad66192f10707`:
- `cloud-deliveries/2026-12-23-final-reader-of-the-set/REPORT.md`, SHA-256 `ad8246c8188ee05b9cd803bfbe39f6870900b89022502cbaffd721b0d68d00b4`
- `cloud-deliveries/2026-12-23-final-reader-of-the-set/final.patch`, SHA-256 `c45507edee10ce05c93b3df005ba6c8d75b9ec2ce92c626bcea408fd29351b26`
- `cloud-deliveries/2026-12-23-final-reader-of-the-set/own/mutate.py`, SHA-256 `794be4ac4ea4b7470d5b81b2a4cb97c7b0e341a73da46a0dd723c165978db402`
- `cloud-deliveries/2026-12-23-final-reader-of-the-set/own/page_eval.py`, SHA-256 `0014b553b040a0d9e4497bb19426096c0de86e7eb7893db5e2c82f10ebfe132f`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0410-YOUR-EVALUATOR-AND-THE-TEST-SET/OUTPUT_BINDINGS.json` | `ca7956bfa40ef794ec6eba39cca6ffd85767ee6713253a0fa20f4c2ac6faf8af` | it against the test set; your branch `dot/0410-your-evaluator-and-the-test-set` at `d7c5ca27332b748b2d8f2639b7ba970095499c2b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. At least 300 changed versions of your own evaluator, made by rules and not by whim: each comparison, each border, each width of a number, each order of two actions, each name lookup, each member of the record, each counter. First check that each changed version differs somewhere from the right one; those that can't differ get a reason.
2. The whole set (320 documents and the 110 of the patch) against each. Which survive? Sort them by kind.
3. For each survivor the smallest document that catches it. Then as few documents as possible that catch all of them, with the records of your right evaluator and the reference's.
4. Faults that only large runs show: how small can the document be? A counter of 16 bits needs 65,536 of something: of what, most cheaply?
5. What do the survivors have in common? A rule for writers of test sets that would have led to these documents without your experiment.
6. How many versions would a second person find that none of your rules make? Let a fresh reader invent 20 faults, and count how many the enlarged set misses. That number is the honest measure.

**Give.** Branch `dot/0437-what-a-wrong-evaluator-gets-away-with` from the base, holding only `dot-deliveries/2026-12-23-DOT-0437-WHAT-A-WRONG-EVALUATOR-GETS-AWAY-WITH/`: REPORT.md with the verdict and its limits first, the changed versions as rules, the survivors, the new documents with records, the honest measure, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It invents the 20 faults of step 6.
