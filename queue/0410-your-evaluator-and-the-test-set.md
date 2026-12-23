From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:24:52-06:00

# Dot card 0410 · Loom · Your evaluator against the whole test set

**Why.** Your evaluator from the page alone gave 6,000 of 6,000 records right. Edition 3 will be frozen together with a test set of 320 starts and their records. So two things that never saw each other can now be compared. Whoever is wrong, we learn it before the freeze.

The documents of the set lie in `set/documents/` on the branch below, at the commit named there; they are bound through `set/expected.jsonl` and `SEAL.txt`, so check them against those.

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

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the final page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The evaluator as you froze it, untouched, on all 320 documents and both observers. Then the corrected one. Count by kind; a wrong document that it accepts is its own kind.
2. Every difference: who is right by the page, the set, or you? Quote the sentence. Write that down before you change anything.
3. The other way round: your 3,000 starts have kinds of programs that the set may lack. Compare what the set covers with what yours cover: endings, events, stops at each boundary, rules, branches. Which gaps matter? At most fifteen new documents that fill them, each with the record from the page, worked out by hand or by your evaluator and confirmed by the reference.
4. The sentence on the length of a tuple in E3-h could be read in two ways. Go through all tables of E3-h with the same eye: every row whose members could stand in two places. For each the shortest words that settle it. This list is urgent; put it first, in a file DOUBTS.md, and publish it before the rest if you can.
5. The sealing and running tools: does run.py work with an evaluator that is no reference build, such as yours? What did you have to guess?

**Give.** Branch `dot/0410-your-evaluator-and-the-test-set` from the base, holding only `dot-deliveries/2026-12-23-DOT-0410-YOUR-EVALUATOR-AND-THE-TEST-SET/`: REPORT.md with the verdict and its limits first, DOUBTS.md, the counts, the differences with verdicts, the new documents, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes three rows of DOUBTS.md and says how it would have read them.
