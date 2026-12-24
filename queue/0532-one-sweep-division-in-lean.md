From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T20:26:53-06:00

# Dot card 0532 · Loom · A division with one sweep a round: proved in Lean

**Why.** Your 0526 and a reader in the cloud, apart from each other, came to nearly the same division: one sweep in each round, and the correction merged with the reading of the remainder. The count is 2B + 2K(B+1) + 2b + 3 in the cloud's page. If the owner takes it, the price of edition 4's long division rests on this schedule for good. Then its correctness and its count should be proved by a machine and not only on paper.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean 4.34.0 with its core library only. No axiom beyond propext, Classical.choice and Quot.sound, no sorry.


Also inputs, from the branch `claude/cloud-2026-12-23-division-price` at commit `1a017e3799a175d8cdc7741e05871c8c74d0be94`:
- `cloud-deliveries/2026-12-23-division-price/1-DECISIONS.md`, SHA-256 `65cefc1100e453637c6551473e453263fe2f74a160c6881b55e961cedb835332`
- `cloud-deliveries/2026-12-23-division-price/2-STEPS.md`, SHA-256 `011ac5ab9515d424306d805e091e3dd73e3fafd64bb26bd26735b1c9934988fd`
- `cloud-deliveries/2026-12-23-division-price/3-OTHERS.md`, SHA-256 `e5aff9a9ef4d3ab5a9c79b60f644b1766cfe2d56a887b6b3cacfb29743845e13`
- `cloud-deliveries/2026-12-23-division-price/4-STORAGE.md`, SHA-256 `662ab9a48e11dc495fe9ea642282106a7ae0595fb82068016a1915381973c470`
- `cloud-deliveries/2026-12-23-division-price/5-PROGRAMS.md`, SHA-256 `02ab3c17f4903fde1f486de1c53d4e2049061f4adb26f1bf332012826eeab2f0`
- `cloud-deliveries/2026-12-23-division-price/6-THREE-FOUR-FIVE.md`, SHA-256 `ecec9d550ade8305581e1d64b22e798cd3feb75685b7419499a8b46b79833180`
- `cloud-deliveries/2026-12-23-division-price/VERDICT.md`, SHA-256 `19303f5e48219a5708d7f0f5658c4b752dae16c0523760f26e7e56cd0a903a89`
- `cloud-deliveries/2026-12-23-division-price/checks/faults.sh`, SHA-256 `452be6e016fc7bdde5c48b44ab559760baae22d9451c7ca2eb4edf0d8bba70c1`
- `cloud-deliveries/2026-12-23-division-price/checks/loom.py`, SHA-256 `d5f94bccd0cc3ac961962ec60f6841ff37ea747cb2bc9024f4d09edf1f91486d`
- `cloud-deliveries/2026-12-23-division-price/checks/prices.py`, SHA-256 `138ec44cfd42a445fdb5e46bd30dd71874cb2dd69a2e8293cc6c93f75a9232e6`
- `cloud-deliveries/2026-12-23-division-price/checks/programs.py`, SHA-256 `6b5703f443b5f791e056186135d6a54861c65b0de2e91a8628323b894357c5b6`
- `cloud-deliveries/2026-12-23-division-price/checks/programs_core.py`, SHA-256 `81403112b57cde12bfcfb1c282b10df451449b5e2d4425e73fcad4967041fc6c`
- `cloud-deliveries/2026-12-23-division-price/checks/records.py`, SHA-256 `d3b41ee6fe7d8056798eb8e4cf1df80f8a57f357daacbc57ffee18043c770ab2`
- `cloud-deliveries/2026-12-23-division-price/checks/shelf.py`, SHA-256 `e55d69b3033550c52c9a2e7944f0d6866ff92435a977f9b18fc685bc8b468699`
- `cloud-deliveries/2026-12-23-division-price/checks/steps.c`, SHA-256 `4377eb7b5bd6ad292092491d88cd49bc3ef779dbaff98744a39d8708bc843dd7`
- `cloud-deliveries/2026-12-23-division-price/checks/steps.py`, SHA-256 `c6144698da7f4531b45c635772d1792c5acfe3832d394b59a84ecfb621e41de5`
- `cloud-deliveries/2026-12-23-division-price/results/programs.md`, SHA-256 `306eb6996311d6e83028db51d27b3c3e19276af6b23cb76d026f10221c16cb13`
- `cloud-deliveries/2026-12-23-division-price/results/records.md`, SHA-256 `97afbe8aec4ef187d9c54d73389004fe73b5b319c161f9744c14cc8429518a75`
- `cloud-deliveries/2026-12-23-division-price/results/shelf.md`, SHA-256 `ed2a4885d4086e28574f9cea5d13747dd68ac7a8996516214d4c793a31d1c2dc`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `841eb91f13d22a39ee7c0df37af62a899f774bc8`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/lean/E3/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3/CHOICES.md` | `ce974b62f3f66621e57d005814fa69e162125b0d0ff0ba00ad4e24e457acd570` | LoomLang at the base |
| `reference/lean/E3/LoomE3.lean` | `728e8975f500980c51ab59c6aebb6bdf68f47bfa5e29eb6dddc1a64810a87cd8` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Admission.lean` | `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Allowance.lean` | `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Checks.lean` | `c050121134fd562e9ef54e6144d80036dfbac9f116116994a4144e8551f8a752` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Decode.lean` | `48818c67cf754d8e1bfb680aabe1fb0f91750e00157220bb0d8c45029bde784c` | LoomLang at the base |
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
| `reference/lean/E3/LoomE3/Programs/Edges.lean` | `21cdab67b847bdc29a02704ad84443bb266e18b2a4736415188938a7c6179ff5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Gcd.lean` | `112e23d7079fca6199335bdcc313431c583043a0cfa6095f7b0306414f73434d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Lemmas.lean` | `3ecf2ba65baaa57769c75ec88815cc2ef797df345bf52014c547b328e37fa58b` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Loop.lean` | `e08891931870fbecb1c0e82b2702d4fe7b3751e0224e2710fdf757ec6145c887` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Parity.lean` | `6e2bf2f26e04a20ec778fc0b9cde47a54c645f807d46510be25ed45369e61665` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/ParityWrong.lean` | `f435c4568745553e6ca003a81612f0dfa7fe9252743d2062f942b2e7faba0deb` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Pell.lean` | `6d36f074a3961969eacfff2b596baa07b0a42bb20dd912de6c338ca0606e6713` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Search.lean` | `fc88e7f1b953b5123bddaadb4ad0c610052fe9fa19f7cd131b4a1053f5db503c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Sum.lean` | `8d50ed8b29d09f57a1573de6fba9a30162d54640ea1acee09887993fab07fd0d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSum.lean` | `af9cf3529f994d9cefc0b5ca83b7da1e2d42d1d5eeffa84f1d23dae8ae0445a5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSumLoop.lean` | `d36c8e6a3ee846885a836ecb2f411d08f713a73346373f83d8d0714f6136f766` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSumWrong.lean` | `e0dc563242afea4fd510902b547f79188157a1eb2b86d89af01e16a3ba3762b3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Refused.lean` | `9985c793354ad65a2712b198deb81ece749171d3bb8b5135528080b42c6641e3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Rules.lean` | `88f03ee9c1e485c35dc9d39816683bb4f6e6b8870130d96c6317e90544f62020` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Run.lean` | `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Total.lean` | `dea23c5d733f276646dee31e708a9082ab3241076ab3e3223b3b7e444619821e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Value.lean` | `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Width.lean` | `5e01f0c61ce2270d9097c9e6e3d11a5e218e1d472096cf1fea0566460da5b9e4` | LoomLang at the base |
| `reference/lean/E3/Main.lean` | `a73992b76006c16f4caebcbe0d1089df569dbc4b03cf6f1483805e5db4355d05` | LoomLang at the base |
| `reference/lean/E3/README.md` | `113ce6fb9310c93c44ee2ed3d8cb6f3bacafd1dd7284dc068364fb37732182a3` | LoomLang at the base |
| `reference/lean/E3/THEOREMS.md` | `c3e7e31f25abaf808cf24cacac7bc6817b72e2da5ca66241480169327ed22dd2` | LoomLang at the base |
| `reference/lean/E3/checks/Audit.lean` | `00e9c8edc8415bfe8012b3ffdfb9e824115de3dfa452e7ef14691a5c541c0cf7` | LoomLang at the base |
| `reference/lean/E3/checks/build.py` | `0563a59fe78c81dd660b4b89f1a4e17fe84fd495c5ad7d1517a5c8d5510a996a` | LoomLang at the base |
| `reference/lean/E3/checks/build_reference.py` | `a40abc8fcd99a13f3f0eb1517fe68744d5490b82b44d89affaf2c80aaf1834d9` | LoomLang at the base |
| `reference/lean/E3/checks/compare.py` | `7929b10a0b87d34b62a095b213469f63bb54785a9bcc5a5b5a145a0c0527cdd4` | LoomLang at the base |
| `reference/lean/E3/checks/expected.jsonl` | `c81bac22bc36fa1fca824cb1e68e93296d903405d1086b6360af5c6560a83a0f` | LoomLang at the base |
| `reference/lean/E3/checks/faults.py` | `f5ef7a0aca5bb4c51e0e27b96a6810f29b1a1ee4b5c5b72837b8ef76ef646023` | LoomLang at the base |
| `reference/lean/E3/checks/pins.json` | `ace242798454f13cd8c976e7dd7993c9c89dca4a45962e69355a3c758f2240e0` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/programs.jsonl` | `f60bd30d2bef49bfe83eecda49a39fd9c6552b8a99f6d3df7e266615344a2e47` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `d58f3ee3c21bf39634ff23734799938a4b39bcaeb49b3b958c411e3aa14cabab` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/ADMISSION.md` | `ed3838b9d3439c5de67daf98011668d1d47ad8c1ea333cd48fc1c85a2955587d` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `docs/spec/evaluator/ARGS.md` | `116d56624f82015b53c3a70dfb5b89ea18119cee1afe02240cf22814051d570a` | LoomLang at the base |
| `docs/spec/evaluator/ARTEFACT-MANIFEST.md` | `1b55fb2fe145f0a34ccedd975b5dda8e72ec1d670d61834c7489a61ffe16e7b4` | LoomLang at the base |
| `docs/spec/evaluator/ASK.md` | `fc12716868be052d044ab11cccc478d757212369edcc4ced5348a2b71194d8fe` | LoomLang at the base |
| `docs/spec/evaluator/B21-COVERAGE-REGISTER.md` | `407443c33d7e94d64476163d354a7cdb949fbe4f5a6b188545042c74ee41033c` | LoomLang at the base |
| `docs/spec/evaluator/B8-RECORDS.md` | `5c1730574f5a074983173d11fec36e9630cb01aed4204d46d3690170c6fefe64` | LoomLang at the base |
| `docs/spec/evaluator/BACKING-READ-CONTROL.md` | `b5a1c9c511ffc06975b32729a48d5cb83b99fbdbcb7b5a787a8b719deca8c481` | LoomLang at the base |
| `docs/spec/evaluator/BITWISE.md` | `46c426a3e0d9301847876d6723901bcc7a0af13f8cf3197ef3caafb31303aeec` | LoomLang at the base |
| `docs/spec/evaluator/BOUND-ARGUMENTS.md` | `b7b6bdd564b999439f6e5c99547c95da26754f161288b950f6f1028f43900656` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-GET.md` | `a42fed126d70f5c27b0ab2691a3cc7c725e534e5c5e76c8342de07a5f10c6620` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-LENGTH.md` | `abbdd86f4a0c26174a2cff388d4503f4d13404540ed8c8645a45050762f627f9` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADD.md` | `d648c54d301ff6b9ac309c57feb4b7e756850f65b71ca276a038a5c034e75752` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADMISSION.md` | `f0da7f1363df9b82ed2b5fd679e17f3d058a70e5c083d6f92109174d639e63a0` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ANALYSIS-CHOICE.md` | `4de7612e44af33f8a65c3eb2cd5fef01b9b60187d41920fdb262939038479c7c` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ASK-REPLY.md` | `3596290a152fa531d0911b1c1bc6658bc61ffabaca82a17102e1165018b06b42` | LoomLang at the base |
| `docs/spec/evaluator/CASES-BYTES.md` | `b558da856f670676e68d087e74ac63b2d41a5aec5611a3c083418f43657fc90a` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CALL-LET-ARGS.md` | `2386c2a2a32a545d045a09c099b451e3ac73428829dbfddc8df631f5fa039b2e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CERTIFICATE-RUN.md` | `c73d41295dfcd07e18abe6c9cb9da0676d8e44c0f2653b1fa3c4b0b596f84048` | LoomLang at the base |
| `docs/spec/evaluator/CASES-DIVMOD-COMPARE.md` | `d991d7712ccfcfe939db8be1fea07630eeb999227c65bf42cdae0ae96f0647ce` | LoomLang at the base |
| `docs/spec/evaluator/CASES-EARLY-LINKED.md` | `0f1a000745b575d43d571f63c8a4851f319685f0cc4876511cef0d6361de1f92` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ENTRY-READ.md` | `8d51e2cc81994f53e00c9039e2286b475d4add9c5b78a060a5abadcb14d321de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-FUNCTION-VALUES.md` | `4eced8a3a2207ed969e4b8f8909cc80e20d3f9606c06cb379f0ae076f00516a3` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GET-LENGTH.md` | `2c8b74331666139a5f2d519998d4bff5d9e799ef49024a44b916f01da10e150e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GUARDS.md` | `86ac684b45cf5d301abd8b86abb4838346120e7be41b0f44bc3bedd2109ac3de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-LOOP.md` | `755f2e4771d27fcde96ca8e810e08d4bfaa2b7666d842637b148a47a1da8df61` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MANIFEST.md` | `e4e3dfc990ac0d8e5d624a45027dc8e3a5aca4f410dcac8a3084a9eb55226ced` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MATCH.md` | `8e98301e796cf937d44cdd3f5dd89b3a4a715287135b0e4e3bdbe70f8c9a5391` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MEMO.md` | `2430d7b9ef2825270440817c7a87eb7eced6d455f4a7b316da2a6e95e9c30733` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MUL-KIND.md` | `da59c39f925b6d33b51be3abc7334417e0ca6626dacf00f52c6cc8ed22acae4b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-OUTCOME-COMPARE.md` | `7d4f2a664842fb6e3db286c1318c36eabbbebb98bedc4fcb064d6c47c1cd8ed7` | LoomLang at the base |
| `docs/spec/evaluator/CASES-SHIFT-BITWISE.md` | `314297d96003ad1ec746300316c733f4c054955dcbc65cb60c4f7a53db687f31` | LoomLang at the base |
| `docs/spec/evaluator/CASES-TUPLE-CASE.md` | `aa2fa9e6b1d392735ae37cfba27c80d11a6ebb5b247da9bd1f62aca9a1637b9e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-USE-ONCE.md` | `a2c311d615274bdaa0aad6a71e2ff73f505728f5d89d1c4b1f50504256f3af40` | LoomLang at the base |
| `docs/spec/evaluator/CERTIFICATE.md` | `a25ee8d3c2e01393e6164c8bbdb66145cbc4d28222017e7ed88abe07fb8e71ef` | LoomLang at the base |
| `docs/spec/evaluator/CHOICE.md` | `890105efdf43ea9bf148bb024b469b3c88ed53a907b265c502a6f3dc66476d38` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/COMPARISON.md` | `be564cadde195bfc5462baa3cfcec38656d636b3b2a70111020473244fe6f1a7` | LoomLang at the base |
| `docs/spec/evaluator/COMPLETION.md` | `a3102bb0153ca14afd6d422965800da300777ee544eaf4a61744362be9f8eee3` | LoomLang at the base |
| `docs/spec/evaluator/CONCAT.md` | `accaf148358d00739b3af27154eeea392f05e7491baead51612de20e6a26948a` | LoomLang at the base |
| `docs/spec/evaluator/COVERAGE-GAPS.md` | `b86945a9db50a5a1b1c3791cd1d74b69a765f9f31346f72277923283511257a6` | LoomLang at the base |
| `docs/spec/evaluator/DISPATCH.md` | `3220462d82a0c5d1d1516e8b6f1e075344c424e82061c63edfa5468b24ec68ca` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD-ZERO.md` | `0e3531e5935caf13e713ba1b4cf0d6956089f9ec578583d817b852ffd5fea52b` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/ENTRY.md` | `06759dede08fb9793665e0ad4ac4f542d363d70785c713d208c6e5553d099df3` | LoomLang at the base |
| `docs/spec/evaluator/EVIDENCE.md` | `cda92c9b2148931275b8a518d177e360b2534978bc92ec99c51ec89bfe1bc2d6` | LoomLang at the base |
| `docs/spec/evaluator/FUELED-RUN.md` | `a83565dbeb0b8ea5db1b311816a144d65709e1a23b7f2420dafa3f4db59f047f` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-APPLICATION.md` | `46483aa32aedfd608269f9311d57d82381b83b3e61561b88a12472fe28add707` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-HOLDINGS.md` | `6bc4077554ccfd7d18a137b44ab4bfbed8e7061bbc19d3915fe32ecea23ec755` | LoomLang at the base |
| `docs/spec/evaluator/GET.md` | `e094f3ac4d444087d3ece65a6aba8f63082fb040a732360b3b45109fe018bb35` | LoomLang at the base |
| `docs/spec/evaluator/GUARDS.md` | `78801e83793bb1cf491773a2e8ee61ea7e8e04fe172bf6bfe29efdbebb06a423` | LoomLang at the base |
| `docs/spec/evaluator/HIT.md` | `755584e1b1cfa0b6b45c2a734e1c5e85aa863954c86401bb9acee72364480ae7` | LoomLang at the base |
| `docs/spec/evaluator/IMPORTS.md` | `c2b669e74dd5cd9774b6a41048c6ee89d25fb744ae6648fb7de0a458f795092b` | LoomLang at the base |
| `docs/spec/evaluator/LENGTH.md` | `ce0cd437f6846db3ef4988d87f531c8f7b9895190f17b1b0c7609c8d802648d2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/LINKED-EXACT.md` | `ff83571b533738512c75ade829980ce524a8114a8585ab433a4c3cabac0934f8` | LoomLang at the base |
| `docs/spec/evaluator/LITERAL.md` | `62aa4ffa19303570d647059fc54f53fcb7c53f4944bd4eecacc526fe91ecd27d` | LoomLang at the base |
| `docs/spec/evaluator/LOCAL.md` | `f1e5ec5ef6499594b11d5ca4fd42cafd875da9efb93610fc65ec5df1e6206314` | LoomLang at the base |
| `docs/spec/evaluator/LOOP.md` | `b92db1d38fc7079b90c2a0ab88b41fb8c1c7f2c5c4646fe0eaef0d579b8953d0` | LoomLang at the base |
| `docs/spec/evaluator/MANIFEST.md` | `eff0dc82e0b5fa1ccfd9c789dc7724e8c5ee5c5ba0340562ae3cb385e06f2007` | LoomLang at the base |
| `docs/spec/evaluator/MATCH.md` | `d5662dc949639079f631f466d3e6c00e6bbb893b61764f573a61aaac7a7934d8` | LoomLang at the base |
| `docs/spec/evaluator/MEMBERSHIP.md` | `304dc9b5b07195eb20202d20f38dc81e056b50cc04ed10526b64d314d8afb580` | LoomLang at the base |
| `docs/spec/evaluator/MEMO-CONTRACT.md` | `40c6d1dcf5abccce1814d33e23a09773dde88be5c2832ea0407953ba2e40f25c` | LoomLang at the base |
| `docs/spec/evaluator/MISS.md` | `c2e4b8933068b0c3dcd786e04fff500fc875d8071c1659660a96906c3e9e1d8d` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `docs/spec/evaluator/OUTCOME.md` | `04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd` | LoomLang at the base |
| `docs/spec/evaluator/OWNERSHIP.md` | `87d3314b15a263b123e615367af5143d01e5d1f8a8a3394a213c0cc1b8ee0578` | LoomLang at the base |
| `docs/spec/evaluator/REPLY.md` | `f5b97fdba84a4e25a78ff3f34ad7723058728bfcd58c2fd673e04e3b27332b59` | LoomLang at the base |
| `docs/spec/evaluator/RESULT.md` | `a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605` | LoomLang at the base |
| `docs/spec/evaluator/RESUME.md` | `8d54189387a188379242018963c6e29eff37d5b4edd9e779b18b382b95a3372e` | LoomLang at the base |
| `docs/spec/evaluator/SHIFT.md` | `f420ea46239842f979a3ee08e04fdd8e6800b9f92083a6e9351644136a9e7b07` | LoomLang at the base |
| `docs/spec/evaluator/SPAN.md` | `256f2ee5634c569177999d42bf41fbea9f2970093d4f1b3723c5bb29f2420d07` | LoomLang at the base |
| `docs/spec/evaluator/STORE-IDENTITY.md` | `cbfd82a5c235c662845fc122e9aed0c27496d2d6af53a84b38946ad10976a5a7` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/TURN.md` | `5cef55d884a9009c34bf25aef85bd90753dfa3887f93f43f19d81e9fd585ac03` | LoomLang at the base |
| `docs/spec/evaluator/UNMATCHED.md` | `20c6024575789c2946c514b8dd80c41e27665450b905702b08639b2f21b150ca` | LoomLang at the base |
| `docs/spec/evaluator/USE-ONCE.md` | `ba66ec0a75d318e958e49b8646ec73924990fb595d2d2d07b3b805e0d9f176e4` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND-B8.md` | `e3aeea7d4314cdac1d4cec3e38cd169a3d8c022949e564af74adcdbaf9f91fe8` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND.md` | `9b6e653b8083368f89d6780aa5a569e608233d53f98281bc20affa5fca21ff0a` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0526-WHAT-A-DIVISION-NEEDS/OUTPUT_BINDINGS.json` | `ce2c108d17db6dd4c2b14e8fe279ac4bb1ae8a15d4ee97af7f43ffbf0adc3565` | your two schedules, with the merged last sweep; your branch `dot/0526-what-a-division-needs` at `2291338e466ffc689a6b5d27f337d511cecd296a` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Do your schedule C and the cloud's have the same count for all sizes? Write both as formulas in a, b, K = a - b + 1 and B, and name each difference with its reason. If they differ, which is right?
2. In Lean, about lists of binary digits: the machine with its buffer, its one digit read from n, its one digit of d, its carry and one digit written in each action. No action may do more; the definition must make that visible.
3. Theorem: for a >= b and d > 0 the machine ends with q and r where n = d*q + r and r < d. No premise about how digits are guessed.
4. Theorem: the number of actions reserved is the formula, for each input, and the number done is never larger.
5. Theorem: the buffer of the stated size is enough, although the shifted value in between can be outside its signed range. This is the point where a proof on paper is most easily wrong.
6. The same for keeping the digits of the quotient: how many more places, and how the second pass goes away.
7. The definitions run: compare with ordinary division for all n, d < 512 and 1,000 drawn pairs up to 400 digits.
8. Five faults in the machine, for instance no correction, carry dropped at the top place, rounds one short: which theorem breaks?

**Give.** Branch `dot/0532-one-sweep-division-in-lean` from the base, holding only `dot-deliveries/2026-12-23-DOT-0532-ONE-SWEEP-DIVISION-IN-LEAN/`: REPORT.md with the verdict and its limits first, the Lean text, the two formulas side by side, the runs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the statements without the proofs, says for which inputs they say nothing, and tries to write a machine that satisfies them and is still wrong.
