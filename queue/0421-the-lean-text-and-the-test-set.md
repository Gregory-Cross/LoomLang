From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:23:19-06:00

# Dot card 0421 · Loom · The Lean text of edition 3 against the test set

**Why.** Edition 3 now has four texts: the page, our evaluator, your evaluator, and a Lean text about which theorems are proved. The first three have been compared on thousands of runs. A theorem about a text that means something else would be worthless, so the Lean text must stand the same test.

The documents of the set lie in `set/documents/` on the branch below, at the commit named there; they are bound through `set/expected.jsonl` and `SEAL.txt`.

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

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/lean/E3/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3/CHOICES.md` | `f7759278c95870abef96aabc4aa351710986d851fa9c3efe0b748457d553a406` | LoomLang at the base |
| `reference/lean/E3/LoomE3.lean` | `0d312889b0277895519f31613e9f7f6f931acb51cf0bafa7b547002753671982` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Admission.lean` | `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Allowance.lean` | `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Checks.lean` | `4f6ece2e48b526fb72091d99b2c37cf91f4cc0280a663e798b4eb574d38b3026` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Decode.lean` | `4d46068c787a8674de98a93c68026117f3a2c6d919749c1f465fb8582b19379e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Compare.lean` | `01ba0ac9e446f2dddecc148e4eb3b3c1573c2e2f5516be23ad04ad7c2283b656` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Count.lean` | `cc9b74245c1e668ca80e7b5ace20f726ac01e4644d231e18f96333c2c36a9f06` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Faithful.lean` | `b9aebf2eee0b8ff559856433f1ffe59dca7e24839f61de6825b8935f44e5a5b1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Invariant.lean` | `49f3e15252b85e90f5f373db9a3285e2129431732d521417a956013b365fb892` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Memory.lean` | `4e978dc0aaf1ae64346761fb8ecc41a818aaa26396b7883a538ff122fcdecb77` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Named.lean` | `3fc40bf7acf3387b027c606eaf0c65721d2b722288c967b360ccccded749dd38` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Old.lean` | `65ab8540a3385994d948fb36dcfb8f663b625871f96526573a33453e923de36c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Paid.lean` | `df30b1efa3dd48bfac5d5cb8594bba8549ab91fbe77b0738c4ed059c72661a8d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Run.lean` | `d627678c9c9b23ecb4837d2a42dcc549a58029e6bdb2a837dde765eaca52b572` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Translate.lean` | `ee6833ab7b81a2aa325a0b4dc72e8d9e56895e8c83725821492eaf3997466d69` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Price.lean` | `9164176bb2a1a652e9a1a8e917823f768918bcb950d87f09075f783e1296b21a` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Program.lean` | `20d2f68f683136213236c9d2f2c20b94b79164a6d621b4b3ca862ba91b3fa181` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Gcd.lean` | `0b76fdfefeb300de18fb5ed10e4d012ea2522f5f515945eef0c8a10380538100` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Search.lean` | `415760d2341f2b103c882629099d9336b74f43c0508a10131b771121b0d27ca5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Sum.lean` | `da30e535c4eca26ca538188a9549478c6222e759e6e73cff5bed924e5ddeeafe` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Refused.lean` | `e5a46611dcf9df6a34ff626215b981a16c947a7654eff4f6a08a5091301b4f45` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Rules.lean` | `33a7755c1f7e73dda831cdd7b8616ee257c859999a53eb5889b154d743800534` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Run.lean` | `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Total.lean` | `923742f5b4f63ffaaaeb83cf8f703866b6eb4265297bd15f3bad26f49147f2e8` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Value.lean` | `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Width.lean` | `af36e4f07f7272adbb1bfd646f06ba20a6d6c5492feac49c8dcfcaad753e1f98` | LoomLang at the base |
| `reference/lean/E3/Main.lean` | `b3e01f559f21ad8a92f96306c4c442cbfd22145c62a8b8fc48970a4a64f9d61e` | LoomLang at the base |
| `reference/lean/E3/README.md` | `df77757a63f9c0a2c5e2f3d513ca512504ee45e970083b12db478a77805a292a` | LoomLang at the base |
| `reference/lean/E3/THEOREMS.md` | `cb44c9f6b8e7c810bad6a36c6f967236e5d554b5df19cab0886b62f7099e39c9` | LoomLang at the base |
| `reference/lean/E3/checks/Audit.lean` | `206a3c2d89ea322a7ce7eb32d991dbf90f63c8a893038859ac7dbc5714363d9f` | LoomLang at the base |
| `reference/lean/E3/checks/build.py` | `9769c57139b2941f2c09c735f1e0509ca28619dcf4b2c7a6d2a5163190ac134b` | LoomLang at the base |
| `reference/lean/E3/checks/build_reference.py` | `a40abc8fcd99a13f3f0eb1517fe68744d5490b82b44d89affaf2c80aaf1834d9` | LoomLang at the base |
| `reference/lean/E3/checks/compare.py` | `0ac8889a34600f71999efe19298359241f437b63a9f493129bcf6f7925e3bbef` | LoomLang at the base |
| `reference/lean/E3/checks/expected.jsonl` | `c81bac22bc36fa1fca824cb1e68e93296d903405d1086b6360af5c6560a83a0f` | LoomLang at the base |
| `reference/lean/E3/checks/faults.py` | `f8afdb1171d883289aee27ab60e9002452cb5bec5ce139e232449ce1e75b11f6` | LoomLang at the base |
| `reference/lean/E3/checks/pins.json` | `a78b7ff9c9b761a434a454c938a123e21ee9b004292aa2fedfd8b52a5a364703` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `ebfc1216e1e148e4af5a3236a424f1d3635497555633c3e885455a4ae802d2dc` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0410-YOUR-EVALUATOR-AND-THE-TEST-SET/OUTPUT_BINDINGS.json` | `ca7956bfa40ef794ec6eba39cca6ffd85767ee6713253a0fa20f4c2ac6faf8af` | your evaluator and the test set; your branch `dot/0410-your-evaluator-and-the-test-set` at `d7c5ca27332b748b2d8f2639b7ba970095499c2b` |
| `dot-deliveries/2026-12-23-DOT-0399-A-READER-FOR-TWO-PROOF-PATCHES/OUTPUT_BINDINGS.json` | `4f92aae8d24a546ae045aa99ba171c8e15562e9ca401b3edf2871828db0e4ece` | a reader for two proof patches; your branch `dot/0399-a-reader-for-two-proof-patches` at `a051a5751dca67ac7a17194954c75b576b453763` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does the Lean text model, and what does it leave out? A table along the sections of the page: modelled, simplified (how), left out.
2. Which of it can be run? It comes with a program (Main.lean, Decode.lean) and a comparison of its own (checks/compare.py). See what that covers, then run it on every document of the test set and on 2,000 of your drawn ones, and compare all that both sides speak about: ending, result, balances, order of events. Is the reader from JSON itself right, and what does it refuse?
3. Where it can't run, take thirty documents and work the comparison out from the definitions.
4. For each difference: the Lean text, the page, or the reader? The smallest document.
5. The theorems: in plain words, what does each say about a program of edition 3? Which would a stranger take for more than it says?
6. Which theorem is missing that somebody would expect first? State it in Lean; prove it if it is within reach.

**Give.** Branch `dot/0421-the-lean-text-and-the-test-set` from the base, holding only `dot-deliveries/2026-12-23-DOT-0421-THE-LEAN-TEXT-AND-THE-TEST-SET/`: REPORT.md with the verdict and its limits first, the table, the reader, the comparison, the theorems in words, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads three theorems and says what they promise to a person who writes programs.
