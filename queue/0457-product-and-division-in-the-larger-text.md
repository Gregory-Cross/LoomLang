From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:24:56-06:00

# Dot card 0457 · Loom · Product and division in the larger Lean text

**Why.** Two people extended the Lean text at the same time: you, and a reader who put and, or, xor and both shifts into the definitions on main and proved that a program of edition 3 behaves as before (extension/EXTENSION.patch below, on top of ALL.patch). That one stays, since it is main's own text. It lacks product and quotient with remainder. A division forms three values in one event, and three theorems on names count one. Another session works on the same at the same time; two answers to a hard question are wanted here, so don't look for its branch.

Also inputs, from the branch `claude/cloud-2026-12-23-lean-third-reader` at commit `0d8ff93d89cbb350d521981dcd603d1dc7c6e0ae`:
- `cloud-deliveries/2026-12-23-lean-third-reader/ALL.patch`, SHA-256 `9497fdc9c6db6a9559b02cbbe681c45851e65ce7efd323ff369e695b3efd6869`
- `cloud-deliveries/2026-12-23-lean-third-reader/DOT-0433.md`, SHA-256 `b421726d1098754e490850eec27022c7918cee10e151e32b6f578415f26fb832`
- `cloud-deliveries/2026-12-23-lean-third-reader/REPORT.md`, SHA-256 `9f9a7dcf461a656073df2502cf41113e947932ea924ddfab8763a523aab82fd9`
- `cloud-deliveries/2026-12-23-lean-third-reader/REVIEW.md`, SHA-256 `c400d7d5c6869bfa59117b86d0656a8ec408bf9eb3bdda8c003c6f3d223ee4f1`
- `cloud-deliveries/2026-12-23-lean-third-reader/extension/EXTENSION.patch`, SHA-256 `35bec469b7231a62dcd9c99dd676b1489eb020059a8f0694ed645bf9c6ba6d75`
- `cloud-deliveries/2026-12-23-lean-third-reader/parts/5-third-reader.patch`, SHA-256 `fd91fe8bd6fda0867d78a0aa3103c63c77e129dc6434b93730926eb98ea4369d`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean may use 8 GB. A large card; deliver it in parts if you like, the product first.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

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
| `reference/lean/E3/checks/pins.json` | `a2d4f0b93119bd7b520b2f86dea0d6e6e717da34a5d547752f1adca1dc19ef2c` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `ebfc1216e1e148e4af5a3236a424f1d3635497555633c3e885455a4ae802d2dc` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0440-SEVEN-IN-LEAN-FINISHED/OUTPUT_BINDINGS.json` | `12fbe1f089b1270c45d5d2f2475f3f0cf1f75f2f0bc5794cc24c35f1f7915645` | your larger text; your branch `dot/0440-seven-in-lean-finished` at `1aa9f1153e41af480f4a9c0c2fdb145164c7aff4` |
| `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/OUTPUT_BINDINGS.json` | `6f1108044aa3e4b9ec041e1a478417ad4ff0ee697537b6adab7bb21f43903d36` | the page of seven; your branch `dot/0430-the-page-of-seven-corrected` at `dcc7fe5c35646cfa5396b5797918d0c1270a3126` |
| `dot-deliveries/2026-12-23-DOT-0429-EXPECTED-RECORDS-FOR-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `a4b046ae60621ac03a27bd8b8dc7a5d6c131e59a88dc1e3d415e02373b68fe89` | expected records; your branch `dot/0429-expected-records-for-seven-operations` at `a318c913388775e9f0c26309e84611ec032b39da` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What should the theorems on names say when an event forms a list of values? State them first, in words and in Lean, and check them by hand on a division by zero, one with quotient zero, and an ordinary one.
2. Product, then quotient with remainder, in the style of the extension: value, price, digits read, refusals, stops.
3. Right for all numbers: the product; n = q·d + r with 0 ≤ r < d; what the text says for d = 0.
4. 'As before' for programs of edition 3 still holds, and the old theorems, none weaker without a word.
5. All 2,000 starts of 0429 against your records.
6. What of your own text in 0440 is better than the extension and should be carried over?
7. What rests on what; no gaps, no new axioms.

**Give.** Branch `dot/0457-product-and-division-in-the-larger-text` from the base, holding only `dot-deliveries/2026-12-23-DOT-0457-PRODUCT-AND-DIVISION-IN-THE-LARGER-TEXT/`: REPORT.md with the verdict and its limits first, the patch, the theorems on names, the comparison, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It tries to break the new theorem on names with a program of three lines.
