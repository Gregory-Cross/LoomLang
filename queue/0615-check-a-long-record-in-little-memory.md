From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-24T08:49:34-06:00

# Dot card 0615 · Loom · Check a record of a gigabyte without running the program again

**Why.** The record is what somebody else can check. Compiled programs now write a gigabyte of it in seconds. Who gets such a record should be able to check each line against the program and the lines before it, with a small program, in one pass, without our evaluator and in memory that they can afford.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**Edition 4 has its final series:** the eight patches in the folder `series/` of last-lines-four, on this card's base. It takes the place of `edition-four-final`. Edition 4 isn't frozen yet.

Don't put two file names that differ only in case into one folder; Windows can't hold both.


Also inputs, from the branch `claude/cloud-2026-12-24-last-lines-four` at commit `86e5a53b640eac849ce8ce3668b90aee4043cf39`:
- `cloud-deliveries/2026-12-24-last-lines-four/INSTALL.md`, SHA-256 `e4df8d915c55748cc3c3dbbcaa6371d42ebed94cd18faabf80476195b7461882`
- `cloud-deliveries/2026-12-24-last-lines-four/REPORT.md`, SHA-256 `71c2c537c2f88130749e128d25395c40b60f462cea314ff7cfc31ad8a986ec10`
- `cloud-deliveries/2026-12-24-last-lines-four/read/DIVISION-PRICE.md`, SHA-256 `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46`
- `cloud-deliveries/2026-12-24-last-lines-four/read/EDITION.md`, SHA-256 `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d`
- `cloud-deliveries/2026-12-24-last-lines-four/read/MEMBERS.md`, SHA-256 `39e18a14361c4aa9096349ac11d457a47d122ad76e9e2dc8590042eba00accc6`
- `cloud-deliveries/2026-12-24-last-lines-four/read/README.md`, SHA-256 `1a3c76202d1444db8fbfc45c1212e27944730ef38214a5ad2c246511bc2de25b`
- `cloud-deliveries/2026-12-24-last-lines-four/read/TESTS-README.md`, SHA-256 `437c693274619aff672776e6246a562811f0fdc397902938c5faa4037624244f`
- `cloud-deliveries/2026-12-24-last-lines-four/read/WORDS.md`, SHA-256 `23a7c28a3b6b97fcb685f1b6625559b1d08e1c0a61df063894ec5f4710e0145a`
- `cloud-deliveries/2026-12-24-last-lines-four/read/descriptor.json`, SHA-256 `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59`
- `cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch`, SHA-256 `1a6983dd2f0f9b2784e392e348ed0de3c4146c248ab6f0d9e9a713c717933e36`
- `cloud-deliveries/2026-12-24-last-lines-four/series/2-edition.patch`, SHA-256 `a948c6acb76eb7917f4aad267098cf866a907d948d78c24f9a4fc9411966a860`
- `cloud-deliveries/2026-12-24-last-lines-four/series/3-compiler.patch`, SHA-256 `3350e30e449e9983030c5c3fe5eba42282607aada3a054ed49fb66e22ee5a518`
- `cloud-deliveries/2026-12-24-last-lines-four/series/4-judges.patch`, SHA-256 `fc9e7920ed6fae1d2d3e7ae0216df624a0953cf06eb4ac02691309fb453f26c0`
- `cloud-deliveries/2026-12-24-last-lines-four/series/5-last-place.patch`, SHA-256 `c01b9a39f5b9782197691f6610708b7c68045961631e81f82b38f1442af64b73`
- `cloud-deliveries/2026-12-24-last-lines-four/series/6-design.patch`, SHA-256 `ca507ca756b66a41f6c8c826450e537c00a769e5e2c5ac5b0909b5e392f4fb6c`
- `cloud-deliveries/2026-12-24-last-lines-four/series/7-lean.patch`, SHA-256 `5b86aa1f039d4443c3c773c34b03596cbef41e4a52c900a6e9314ae5bfdbcfdb`
- `cloud-deliveries/2026-12-24-last-lines-four/series/8-old-gaps.patch`, SHA-256 `1b0b37ac5cb89c28fff08c706a749de3410592d427a87aeb85ad3cee262d34a2`
- `cloud-deliveries/2026-12-24-last-lines-four/series/SHA256SUMS`, SHA-256 `c5682d690f66cb697febb29e4cb05b8e5c800364607ac5c0d1cc574f5131cb73`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `8ba9ad8342462a56fa6176ba742d27f7528db4ee`.

| Input | SHA-256 | Where |
|---|---|---|
| `.gitattributes` | `b0b842b6dcc7be0621a1e07fcd53da900398453812eb6f36ebd866056616ba46` | LoomLang at the base |
| `compiler/m2/a1_compare.py` | `2a14e7d6527a165692bac7b09657821bb1c8d03432d32532272daf9703777b07` | LoomLang at the base |
| `compiler/m2/development/a1_frames.py` | `5118429a73314809390f2e290b6edee44a359ef51aafc0cbf7c4e582de05fb77` | LoomLang at the base |
| `compiler/m2/development/plan_runs.py` | `2ebde63331c7fb5196848c046a2d5af0489c137660c33641325eef695110b621` | LoomLang at the base |
| `compiler/m2/development/profile_names.json` | `368bca26c1c124be50eb58eddd470b918e8479e50f3902de841d2cf660e026de` | LoomLang at the base |
| `compiler/m2/development/stream_compare.py` | `1f36b49f726854b41f46d4288e391524d305b010fe908db0d28ee07e32b034d3` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.json` | `fbb1a0a68047ad1601dd20be6db7e1c933aa414db8fe4003903012b3533a6fe5` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.py` | `92504da38720df89902b91ab6f9df3c76872be1a648de0e90c7c9bb091086bac` | LoomLang at the base |
| `compiler/m2/development/stream_reference.py` | `97bb91bb5f90034dbcd5efe1d50a3a5fa50c095fbb370b9e1ff7b918040d9a14` | LoomLang at the base |
| `compiler/m2/integration/p2_gate.py` | `728dfc1ede8f240b0b90ca59408aed6236daccdef9c939a801bcbbb9e67a86ac` | LoomLang at the base |
| `compiler/m2/integration/p2_gate_test.py` | `131411974d8d9876584c8e09c70d42079e956fbc59a8c07869d0f648ff048a5e` | LoomLang at the base |
| `compiler/m2/integration/p2_receive.py` | `4e0ded6337d056abea05ba7d2d909d8d5856ae1cdb0a6b4a9a0da27855cd3d22` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3.py` | `8139089eb7885c768ceff3ff7a07533f611df5ebcfcb604441879208c40742f7` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3_test.py` | `41953d750b119d6b39335ff9aa39ccc5e41e7cfe6093f0191d7f18bba532cd84` | LoomLang at the base |
| `compiler/m2/integration/p2_resolve.py` | `b3baa6d23ecf8241de4f67dbf6ce20c953a9b46a21e3dead7e66b2e734c323e6` | LoomLang at the base |
| `compiler/m2/integration/p2_runs.py` | `facecdb6b43d87b342040e1ade40fec7519f448e0552e794e73346de830c1864` | LoomLang at the base |
| `compiler/m2/integration/p2_verify.py` | `d2cb78fb32ae1f5bb3472853c92a26e812957affc15349462818d0bf728a58e4` | LoomLang at the base |
| `compiler/m2/machine/a1_bundle.py` | `e0121ee5d6186ff9fd7804fb3836362ee31b7b4efbcbd3e64003ec77d04ed81b` | LoomLang at the base |
| `compiler/m2/machine/a1_emit.py` | `b416f10be315f5ce3fe922f71298d7ec8af99b045aa2589014fe78c78327395e` | LoomLang at the base |
| `compiler/m2/machine/a2_export.py` | `081073a7ae849406f591b6993f0d33bf98d6d12613bd20ce08cf2ee042b1a496` | LoomLang at the base |
| `compiler/m2/machine/a2_subject.py` | `a69d0d0bb69da60bd5e4c5da2adc41c158b68fe5d5c21c1dfcc8984d5000cefc` | LoomLang at the base |
| `compiler/m2/machine/arms.py` | `f25bb6459db0bdeef6306de50e9afb021cefff172ea2b01d853bd3cc8b4f0530` | LoomLang at the base |
| `compiler/m2/machine/calls.py` | `058cbdc30068ba317b4baa067f1883d5283d1e6ac3dbd375f80ffc4d95fac674` | LoomLang at the base |
| `compiler/m2/machine/check_image.py` | `0b3b5029ee8d45fd86efd028b5fdf2fdb2ce8fb4fad136ca469eefdeb1301824` | LoomLang at the base |
| `compiler/m2/machine/choices.py` | `7ceb7bff9acb47a5169832fc7cc947e71d4e44d122ca09a5b488d926c1cb0f15` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `e0d359ef385efc6d83d81fc78d90750bf6e02a69a9d724682af4273d9a72e82a` | LoomLang at the base |
| `compiler/m2/runtime/a1_analysis.h` | `a7d23e259d6b5a1692318fe85a0987b8bd9e21558dec6f7650270fab98d2491e` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `de48c57a61664094753658109f81f39ded8181b72c71b02cbcc061ec1dc31118` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `d72b214aa0b8ff6922634a837ea66e5d6e316811a338d2514bde585fd31d3315` | LoomLang at the base |
| `compiler/m2/runtime/a1_rules.h` | `34abef218fc9ff5c3bca4c06a8bb2eff13dfc43aa355110a5d3e7c4215099c9b` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `a7ff04a54760071909c427a8a01b041e9e428b86f8d4f166c92d3ba328045638` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `reference/ocaml/run.py` | `b84bf6409856eadbe3609d3e374f49362745e18360b749d588b16060cb3fd8d4` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `59f9d15c1880ba6b4c9a7ab74ab02c1435067921c0dfcc4e8ba677f8a974b9b5` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `4dead94dab360fbf91dd7077297169c2ea2388e97d9399d65694efc235782160` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `2b47bb790cb28c4bc38889990d6af7fc64a8db4db4ef9224753e01fb246db50d` | LoomLang at the base |
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/README.md` | `97a60aa6908eae3fdc70c89ab394881da98d834ca5baefc167ef39ab05f4bc99` | LoomLang at the base |
| `reference/ocaml/a3b-program-starts.json` | `bc701821dd18c2e779f289407ac636a930f3e5034205223c4532a8f1d58133f9` | LoomLang at the base |
| `reference/ocaml/add-descriptor.json` | `c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608` | LoomLang at the base |
| `reference/ocaml/add-graph-starts.json` | `15d48029653b314ced798be3c98f645143e40c0b17d1bc7a153227965ad634c1` | LoomLang at the base |
| `reference/ocaml/add-grid-starts.json` | `7b433ff952b963ccb0ef0d82b92b8b62991327cb0aa09452840c0b0bd26b4572` | LoomLang at the base |
| `reference/ocaml/add-obtained-starts.json` | `b10a6f34b11b268ddc4e67922275328a60e8bfa7a7b8c8550c9ad3e36c210091` | LoomLang at the base |
| `reference/ocaml/b13-author-starts.json` | `aee9ae293bebcd04ce81dcc9eba84bfc0da100a25134dedf784efab8a54783e7` | LoomLang at the base |
| `reference/ocaml/b13-certificate-starts.json` | `8780f2f60a39295b9bbc78b502b0368bfe1a1f5643c4a38c2bed2dfe93ef0e80` | LoomLang at the base |
| `reference/ocaml/b13-program-starts.json` | `ee8bea85ebfeae1082d479b82b85b5bfa78837e58808f0242b4cf7107c351a6f` | LoomLang at the base |
| `reference/ocaml/b14-program-starts.json` | `dd5cc858d1d5be9b9bee627d3aeb0582fd658ae4a194d0ef1d3a5c9faec92cfa` | LoomLang at the base |
| `reference/ocaml/b15-program-starts.json` | `8d5eba22e0b4bca2526817e1ec947ad63b754370b78e03c8050d77bb7349f4a4` | LoomLang at the base |
| `reference/ocaml/b16-admission-starts.json` | `70f9563bd7ca3250f307bade4f1c6be24437ad68e03495b909f69bbb9e4f2d2a` | LoomLang at the base |
| `reference/ocaml/b2-program-starts.json` | `d39780f2d2ec69834fad6a6e25b829a2833284e2f78b1061e3414678007e961f` | LoomLang at the base |
| `reference/ocaml/b3-program-starts.json` | `9ea0014d4abfcad40831a38901ede9ed558d1e04564a7295439c7ee8927972f0` | LoomLang at the base |
| `reference/ocaml/b4-program-starts.json` | `27500636ab7a05ab4ffc9eca9161549060c157584e2c21b11ff2be6e27851c3c` | LoomLang at the base |
| `reference/ocaml/b6-program-starts.json` | `afadb03b0178c73e6796f31f6dd6076937a566c0588791ddf1b9f79cbe637e20` | LoomLang at the base |
| `reference/ocaml/b8-program-starts.json` | `e22557232b22d2e49bbf1307c7a35560f91d8e63e5d9c91744e878dfdd198d40` | LoomLang at the base |
| `reference/ocaml/graphs/add-three.json` | `52bb164d6a9cfe14c8b320120132ff54d5b4c42559be3819e3f3ae170e00ba4d` | LoomLang at the base |
| `reference/ocaml/graphs/carry.json` | `fa1b4017ad952a04c84725545367f90b6131674bc49098538c808376b71db433` | LoomLang at the base |
| `reference/ocaml/graphs/fresh-off-schedule.json` | `4f1549708669aef9c27c825238f712731d08f9037c3b0f08539b22d839a3cff6` | LoomLang at the base |
| `reference/ocaml/graphs/literal-five.json` | `1865fe38e425fcb4af181fa5a189fbbb15b61c6ad873c7d33226212efa876f30` | LoomLang at the base |
| `reference/ocaml/graphs/local.json` | `c7b228e696a2cbac4357c110b50aa5858a1bf84df6f256803dc46746a214e224` | LoomLang at the base |
| `reference/ocaml/graphs/sub-seven.json` | `36eb5bdc8295a61af0219be40e8d53a287410b5e43aac0bcf0411b6a41fc9fca` | LoomLang at the base |
| `reference/ocaml/linux-quickstart.py` | `445d207423c68a7aff1c2a24a3c0f21d7592e7978723feb3cf06c4542047d2b9` | LoomLang at the base |
| `reference/ocaml/src/admission-sites.json` | `3efa130d80d150c954c2d93917ce3a28cdf090c3f7aaa5b03e9bd37eaeda7bab` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `ecc498dea64680739059b5a0ab555c7775bd1ed41268cbc32bd60db2eedfe5f0` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `ba71a50eb8f81ec0649331df419b4085bb2eae3567411e99a0a119a53bc1d483` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `46be7fb5f063e9f09dc449ab4e609e23ebf2a43cd7fa78115b7f8314646f5f2d` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `9eec936a7c1ef8e353e988a9a0f22a60216e3c8d58f739495f3c7eca7b88b6d5` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `reference/ocaml/sub-descriptor.json` | `ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6` | LoomLang at the base |
| `reference/ocaml/sub-graph-starts.json` | `6e64a3bab4245149a208fa0f79e4c98e872d28297e34a1358f1ec886095be9cc` | LoomLang at the base |
| `reference/ocaml/sub-obtained-starts.json` | `ad44548fc3493b62ad1221d492edb9031988976bbf4ae4e022a1b1e02cff38be` | LoomLang at the base |
| `reference/ocaml/tests/kept.json` | `23f1f82b4255d12f10a347b8364409011a32d771c854e56bbb92f64ead9a6d77` | LoomLang at the base |
| `reference/ocaml/tests/kept.py` | `5f2152dca8265ce01269e0e3c607fc513636ccfca7da565480974d9c547ab3e4` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/README.md` | `40b850e7a52b0d3a3a1ecf4c52a83de9551c9e6528b109b4a9ee56fd253fec31` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/compiler_tree.py` | `5c171c5df56c0829bf69dfaf5892eb3c531a09bffb02487e25a02ca021854ac6` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/guard_tree.ml` | `d429d9df4c13e34ce0cf245c58e49262b85c82cce43b60a9df9086e82d4450ab` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/scope-rules.json` | `68979a0cdd4d6e3b76fddf5a71f18765f080ee075b23daf77fce8ac5d23dbc89` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/selftest.py` | `df442c283ae2f3c4dce29e4e3bffe1d2443297cad58fc87473dd9f88ac94ef17` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_gate.py` | `ff1419aa46e5a297450ff1285e28a9faa40fba4914ba307da5f11c81c710db33` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_guard.py` | `c07a14d296e46cbf896f59b063093ad874eed995998da99d54ab2a6a6a918d57` | LoomLang at the base |
| `reference/ocaml/tools/written-order/DESIGN.md` | `3bf86f0aa52a412e7b76f8eafa0e58b4bbd5657008e8c3ac5d87904c2dd3278d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE2.md` | `802104d9c7b1e2e0d178291341eb265ba9cb68abd73d31c9a63e356a9b229426` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE3.md` | `1e353d1b5ca62f2e312c5747f1a52003503d2e2746fc70b2d3a5a8d1a10c1019` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE4.md` | `87cacc0a178494f8ee928b65fc4d6d12c417a0be778882709ed9dc6998197dac` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE5.md` | `c30ae594861db8e700eab8b63ba8304163f21bdbb400ef2d87a0b1270bf194cf` | LoomLang at the base |
| `reference/ocaml/tools/written-order/baseline5.txt` | `8d56fb3bcf6ab341174ebd25112ac36a3d63199f4c20cf9d739b4034db19331f` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls.ml` | `c88b33331448b68468923f28da7aaa092b06f86760616c295b540a1833ca079a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls2.ml` | `24e4267f1774c9683c6df790739e6a9d8d5503547e0f3602f7c6f7f6e36886f8` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls5.py` | `e312ff78a52dc9b5a2a32a1f46afd78cd32cc418a93f0ec5b68c023d546c9aed` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition.json` | `abd5f435eab4eaa1bd5f0b0d002e1c2fa8155eff4b3819b6794fc2016c6eb559` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition2.json` | `1c544da401f6da3dc6459e283b99cc493d85e4e09363e38231e915055a708db7` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition3.json` | `239a37c7d058ade4682f9c4942f0ee3a4550d9979ce97834248e9a62e895503d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition4.json` | `19f0b13c23110381ba1befdc293f2d3d885e5f5ff1e519eed90d9acc4c958e1a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition5.json` | `fe978052f42c58a7025c775ecf3f9e5b5baf5d4f9ba882fa918448a0aad8e821` | LoomLang at the base |
| `reference/ocaml/tools/written-order/rewrite.py` | `cf3308313e5a7283da4c6c105198b2059bee734988e2697e5443c8af5f6db7e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan.ml` | `ac68641b30001d40c1f603c5d310d9d32e6c3d4aac308afea1395154a401e1e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan2.ml` | `fab6c638b2001e94ef729577d88820855e02bfd9b1185681a57b7415e4124cef` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage2.py` | `f1b6027f9826e867a42bc94ba7075b7157caf6e501ced6e13cc6f489889c8424` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage3.py` | `2836021854b025fd8f109208159f56d67dbea7dd5bb54aa3e114dc55e946a95d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage4.py` | `26d22bd5e944821e03c90a1d24164f43bd641252fbce13457bc56e4bc4174463` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage5.py` | `caaa36f6c93a1e847b86d3ba69cdf034b6230b687cbc0fd416f874a985531877` | LoomLang at the base |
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
| `compiler/m2/editions/E1/EDITION.md` | `ea9e8dd5f67f603287ecf5ea66e919945d56fbbce65f26cdaae63c6a38441606` | LoomLang at the base |
| `compiler/m2/editions/E2/EDITION.md` | `83746ba221b156b44f9e591b15d6c53b97210c37a5601c843c1ffe122670723e` | LoomLang at the base |
| `compiler/m2/CONFORMANCE.md` | `f5dde23886d5bf29a990dd06f6951a7f9def0e399552203f9aa3602098f7c701` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `docs/start/CHECK-A-RECORD.md` | `5f4f93759a92cafcb958f151b24c82b56cb4488ffb3ff95f58e964aa64acf510` | LoomLang at the base |
| `docs/start/ENDINGS.md` | `5f74a3f4084057432292422bec8c0cdd5eceb217deb36d93ba6e416c14019d4e` | LoomLang at the base |
| `docs/start/LONG-LOOPS.md` | `2848330dfbf8c9f1e83d06afc30d966d8508b25b10577749465333b953814dfd` | LoomLang at the base |
| `docs/start/MESSAGES.md` | `fb4d2c98fc542f3793b057a9f6b5d9dd5c9493badc167f41435a0b8d3aeb42b6` | LoomLang at the base |
| `docs/start/MODEL.md` | `f44142a87dc7d89f5c6852362bd8ce83127fd8a60812a6d5a7918848300924f7` | LoomLang at the base |
| `docs/start/RECORD.md` | `22dee9018bf13d1346e57ecd299f57022baee4b81a2929967a15343eefe3e34f` | LoomLang at the base |
| `docs/start/RUN.md` | `36f70724c57fab5c4fc9abde55be455c186cca8c744108646ff01ff51704eba9` | LoomLang at the base |
| `docs/start/SHEET.md` | `c97b71308ffc88af8d3953adf88de0f4c6f8d2586a775ba6da8a9fd50aea4bb7` | LoomLang at the base |
| `docs/start/WRITE.md` | `27915e4908cefcc29575d3f893978939aa032ef64dc47f0e30eb71c84c7935b0` | LoomLang at the base |
| `docs/start/check_pages.py` | `c1c209951310b279149e2267f1fef5571798bdb9f9d2834be478f68b50d9ebb0` | LoomLang at the base |
| `docs/start/first.json` | `2f9da94d544114c28b50fb0db227eb2b7755c497344508ea1038165154f7804b` | LoomLang at the base |
| `docs/start/interrupted.json` | `bc23d49718496580509aeffd125060ff99004f9ae07940999909136e7c6dac19` | LoomLang at the base |
| `docs/start/loops/equal-10.json` | `d49550f3b70a420e488ec79f95fd418aa57a798b38da3908bf2ab6cadd722285` | LoomLang at the base |
| `docs/start/loops/equal-2000.json` | `bc19f305de5add22e9f7ba1ecc131e127cc11593f9d811709d4a68b7f0a745f5` | LoomLang at the base |
| `docs/start/loops/sum-2000.json` | `2c5af6188c0fc4d05ce5eba25847de9bb4017e05695f5d80e750a9be0a06aeba` | LoomLang at the base |
| `docs/start/no-solution.json` | `6c0097c986e5235fdf2867a9d631668b15c1d96cde40f31fba92d94e4739a1a5` | LoomLang at the base |
| `docs/start/read_record.py` | `e037ee4f1ddaf19182d19f83313a37a9a0d62059153aba5c31d034d7a04defe3` | LoomLang at the base |
| `docs/start/stream-loop.py` | `512e6e57db79caaa970333a3871b484134c4f60f7a8cc5415e93e7b994315418` | LoomLang at the base |
| `docs/start/sum-4.json` | `c59ce8198905ab4768156db09de47200088b03648a2932e216a309d4509ac25c` | LoomLang at the base |
| `docs/start/times.json` | `571cf9afabee81554496419ae6516c106d11c9e10cf6246451432083149cb694` | LoomLang at the base |
| `docs/start/unmatched.json` | `035559e0c7d65faae35914b6d54cbece047f937bdadec01526ccf0061f85e31b` | LoomLang at the base |
| `contrib/evaluator-rust/.gitignore` | `02e7b40893c74a993a139de7b0f85d8cf2eaea57d544effd576920a514872af4` | LoomLang at the base |
| `contrib/evaluator-rust/Cargo.lock` | `f32bb5e3f1699db50afa68e5c19ee538d7e7375ba16bb6b54970b97b94af1629` | LoomLang at the base |
| `contrib/evaluator-rust/Cargo.toml` | `81edd30cfa373f0adb88241f68474932606c7c84cb46d50670c2f24899e64d32` | LoomLang at the base |
| `contrib/evaluator-rust/REPORT.md` | `4b7ffd8421727e5d5b931cff73ecf27672d2000cbe6b5987c741302c631d121a` | LoomLang at the base |
| `contrib/evaluator-rust/compare/build_reference.py` | `b0b7edaa0c06ee6ff71527c5849641fc64f3f9793ab0e09cf5f2544b944fa5dc` | LoomLang at the base |
| `contrib/evaluator-rust/compare/deep_and_long.py` | `33fa2f4e83a2e7c5f2556b89ba31c708c16dda00413458ff53fa02f6a4d7c5ff` | LoomLang at the base |
| `contrib/evaluator-rust/compare/edition.py` | `13b1d25db61088a35318c8fab78ea99477b497cd3ba3418a555f6272009d95a9` | LoomLang at the base |
| `contrib/evaluator-rust/compare/evaluators.py` | `b0c22311ce70e2d267648b1e50dabb9237f119143151e538e01313000841eb71` | LoomLang at the base |
| `contrib/evaluator-rust/compare/exact_grant.py` | `e1b5da8f14da9ba4eef6e24e271348b042113bed3535f513ec7472fbcfa1b4ed` | LoomLang at the base |
| `contrib/evaluator-rust/compare/generate.py` | `229dd560faa6f07cb969a71b7359bf93e4023102a1adc2c69088b635fbf5d879` | LoomLang at the base |
| `contrib/evaluator-rust/compare/planted_bugs.py` | `f3ff1fc6b75e711992ae8375fbcfd354074d7a52e88401318f80d99b2a86bc2b` | LoomLang at the base |
| `contrib/evaluator-rust/compare/random_programs.py` | `6127273f0d49bc5ef8f8aea841c200298862f6248e46af3f681c7831eff92d4d` | LoomLang at the base |
| `contrib/evaluator-rust/compare/reader.py` | `1dc8f108cef63e7b758c0082bdbbdf98811cb93955618694c7b774db7bfe58ad` | LoomLang at the base |
| `contrib/evaluator-rust/compare/refusals.py` | `0983f9d0911d00bf35692b8ba14a95f0445ac558f3b38ee7ae88326da57055f7` | LoomLang at the base |
| `contrib/evaluator-rust/compare/small_cases.py` | `6c1b7db8a7d086993bd61e7bb3a579f8810ce0f9f1f46075208480f1856bccf3` | LoomLang at the base |
| `contrib/evaluator-rust/compare/starts.py` | `0c460eda0f93fbade554e60c0421663019551cc931b085e5eead55c41bd0c80a` | LoomLang at the base |
| `contrib/evaluator-rust/compare/test_evaluators.py` | `15a610deaee7ffb29db56b520c3f91411c6c834fdaa996c7121e1562f13cb0a5` | LoomLang at the base |
| `contrib/evaluator-rust/rustfmt.toml` | `f74204a6f92aa7422a16ecb2ffe2d5bae0f123b778d08b5db1a398a3c9ca4306` | LoomLang at the base |
| `contrib/evaluator-rust/src/admission.rs` | `f0c7184afcbdd0ee98dbbb1d4e61fd8516f9ab34670029890f2b51b9d5b028f1` | LoomLang at the base |
| `contrib/evaluator-rust/src/code.rs` | `d2cdf3978db2e94f23f68280314591679f1a9673bc96334e8120cd7614ceef04` | LoomLang at the base |
| `contrib/evaluator-rust/src/document.rs` | `3501cd4cb3ed7d072bd29d815a0d69e902b911cb3ed77b290c3443c19e85084f` | LoomLang at the base |
| `contrib/evaluator-rust/src/json.rs` | `8c4eff0a3d4530720e337afc01c9191508c5daa133e72e68595f4953adbb6030` | LoomLang at the base |
| `contrib/evaluator-rust/src/machine.rs` | `7a01560df009f6b3f2522696e6e53582209f106774d2faaaae7eb736007fdf49` | LoomLang at the base |
| `contrib/evaluator-rust/src/main.rs` | `e53cf49c5dcbcea8ffc88889da91eac15cba46de02be572ef43b48819b06e3a5` | LoomLang at the base |
| `contrib/evaluator-rust/src/memory.rs` | `90aedc031bfe790465503b62fa3e474b0edfe22f88b5c86326e09557cb7e1d22` | LoomLang at the base |
| `contrib/evaluator-rust/src/nat.rs` | `62e26d64228696cf1ebd076154770f26d812d8fc4cab384af917941c4823541a` | LoomLang at the base |
| `contrib/evaluator-rust/src/output.rs` | `b1331bfaf460037068346e3c9187c145452c9824872a14b6968aded32ad8dee4` | LoomLang at the base |
| `contrib/evaluator-rust/src/prices.rs` | `69dfc4bbcc293ba7fba453917adfa1be653f9214ec42c1109a13b772e70b645f` | LoomLang at the base |
| `contrib/evaluator-rust/src/value.rs` | `782a32c08c87f03451915093c24adb53d8edbef493b25ab561b30d38a55c3190` | LoomLang at the base |
| `contrib/record-diff/README.md` | `893182268a0d46a2e8d4045217e832a3a70c381a5b94e80e3fb94d4ce0c539a2` | LoomLang at the base |
| `contrib/record-diff/TABLE.md` | `d2947627f9693ee6bd221152bd739670c39daf85ba1c4572f7e996ea19dba85c` | LoomLang at the base |
| `contrib/record-diff/record-diff.py` | `54199b2c314b48f5330cde636a137538231d68c904d9c537b561b1559745c411` | LoomLang at the base |
| `contrib/record-diff/test_diff.py` | `41799d1547f00ac2f8204bc2a4a6edbe8dc85710ad2d90c388d8c7212aa01797` | LoomLang at the base |
| `contrib/second-set/README.md` | `c08358b810c0e520d2855cf2abac8b7601a8ea0d46d1e7bc93faf95c82b6fc6f` | LoomLang at the base |
| `contrib/second-set/answers.jsonl` | `d3e2a4c4ae85139d326aac6fa8b057b1c4c4c9eab75b6c4f0ce1d684e3864d5f` | LoomLang at the base |
| `contrib/second-set/documents/add-129.json` | `9d58aa2695dc5d9d40439079f3e6aea70907c334297154738494166b1bdad6fe` | LoomLang at the base |
| `contrib/second-set/documents/add-130.json` | `98d65bd830147e55418bce04e2696503439b30859cb83749845097aa80e534f8` | LoomLang at the base |
| `contrib/second-set/documents/add-144.json` | `22f46adafa3a1e7ef8431e34a9d2cafaf2f9b0e66624ac714341a0297b5220d1` | LoomLang at the base |
| `contrib/second-set/documents/add-80.json` | `d5a336a9352d6697c7fe41fb2ba0f5dccb987573d5406114752266a16111136f` | LoomLang at the base |
| `contrib/second-set/documents/add0-1.json` | `dbef84264870a6a98eda78bbf2cc5b7b05f75451fcf587eab314ad9a5964c636` | LoomLang at the base |
| `contrib/second-set/documents/add1-1.json` | `734e8507a5c2285c81369f8926364ac70d3e326ca928e9bf9250fd04b30b9592` | LoomLang at the base |
| `contrib/second-set/documents/add2-1.json` | `f030b00195a297a0118889b3036901f0fc49a8f17edd06b264cddc3060697de6` | LoomLang at the base |
| `contrib/second-set/documents/add7-1.json` | `ae702f480d540c7638ff07ab9336b2a5194dff77d0cc8654c13ecba4a5b72337` | LoomLang at the base |
| `contrib/second-set/documents/alias-tuple.json` | `108140518b1afe10d752b9346a994f9b975abc472e4048e999067ef40533c2e8` | LoomLang at the base |
| `contrib/second-set/documents/all-edges.json` | `00c28b8617421cfe1cefeeebd31d261e035507017f6c26f8061cabcbed9b1add` | LoomLang at the base |
| `contrib/second-set/documents/both-deficits-one.json` | `cbbea3e04830c3533851211ef5e3b2b511e4bea889f4a85d1228bbcc68984a32` | LoomLang at the base |
| `contrib/second-set/documents/carry-67.json` | `c7f24692872ac37cfc75369a4a8927c1884263451a854350837727aead7e5c37` | LoomLang at the base |
| `contrib/second-set/documents/carry-chain-130.json` | `c4527bf95e96d8452a4afe3e409dc5a1d937c61df27abdc476c3e2f8d8745209` | LoomLang at the base |
| `contrib/second-set/documents/compare-129-low.json` | `a8486ac4bbc89cd5b12714719285cda5f42770b189de530a10acc790edca2ba4` | LoomLang at the base |
| `contrib/second-set/documents/compare-129-top.json` | `667418cf162ca055e26e690f2adbadd716628ad14e5e8752a06180f8826ffc72` | LoomLang at the base |
| `contrib/second-set/documents/compare-130.json` | `49c63d8ff3ea5c18db24a1aec545149346c0c7fd0ba65b21806ccfef230c66b5` | LoomLang at the base |
| `contrib/second-set/documents/compare-144.json` | `30644aa8606c1d9a0ff2a6e22ab451ade72fd1e742b0e271aeb3a690a65ede64` | LoomLang at the base |
| `contrib/second-set/documents/compare-80.json` | `e726cd9146771abcc917ef92d0f44ba383edf693dd2752f08cd51a43023c6a82` | LoomLang at the base |
| `contrib/second-set/documents/empty-tuple.json` | `9a5d461ccf7438f30013522818705bda7444dcb6b177ea2bb0a22eb6b77fd6e0` | LoomLang at the base |
| `contrib/second-set/documents/formed-case.json` | `4f624443c064aaed8529014c663cdde7357c702f7aa39e2e2605130d65a52a8b` | LoomLang at the base |
| `contrib/second-set/documents/get-10-10.json` | `9765de84cc8ff6633376933529946abf6161eb04ae275ec8e718c409922d6504` | LoomLang at the base |
| `contrib/second-set/documents/get-10-9.json` | `25093f185ea6c06ae5d2be7421600a18a30724847796f684bb1c06973a5b6000` | LoomLang at the base |
| `contrib/second-set/documents/get-11-10.json` | `ffe099bdd13b210922ca3db41074efba0d02193e6cbd9be75111f9b2bb9b1850` | LoomLang at the base |
| `contrib/second-set/documents/get-11-11.json` | `c694701ccee67532c2a07016e0e38c29c1b67991a3cb7169d3637df324d647aa` | LoomLang at the base |
| `contrib/second-set/documents/get-12-11.json` | `30960f313c06bb036d08ba7261266c577610f99e5f1ef3f5347b111ca6ebe093` | LoomLang at the base |
| `contrib/second-set/documents/get-12-12.json` | `a78c894931192b5b8e1a4b817e3791f560ffcf0086dc1f0628e62e08396dfc03` | LoomLang at the base |
| `contrib/second-set/documents/get-12-huge.json` | `7e25f7d1d08445f2ef88fef26912a753c3bc470f2696bf8efcf59cf5cffb5d26` | LoomLang at the base |
| `contrib/second-set/documents/get-15-14-hold.json` | `e06b54445122d8788858986acce7219996ae0912d84f5b8ed7b71b7b0c36cd63` | LoomLang at the base |
| `contrib/second-set/documents/get-257-256.json` | `6cdc5631ef7e664fa469734ba2d0e6f37435b67bd114eb9b7b9e08a67cdde064` | LoomLang at the base |
| `contrib/second-set/documents/get-33-16.json` | `5370aa00fd2867fd6602c06a007e92bcb92391927a6f99ddcb6bd7a4b8a338b7` | LoomLang at the base |
| `contrib/second-set/documents/get-9-8.json` | `eddb7ab48239c713e95a54fc5919df7e1bb82c606d986e9644d09bf89b5484c9` | LoomLang at the base |
| `contrib/second-set/documents/get-9-9.json` | `a6b194bb1f72c241abc520b0a9d15f0e6737af61b41694bfeb711bb896046db9` | LoomLang at the base |
| `contrib/second-set/documents/get-9-huge.json` | `4f2ca96a08024512d92736286de846e8650ea0e15b30bb21189cdff7c1e69a39` | LoomLang at the base |
| `contrib/second-set/documents/length-10.json` | `17fb9c6349f92c4c6ac3bc647934bd174f37b177423b859b16bfa2e7fa3960fb` | LoomLang at the base |
| `contrib/second-set/documents/length-11.json` | `ccb2c66225877be076011278bf08cce2d99c4ca7c6d496ff85846e6b290f5167` | LoomLang at the base |
| `contrib/second-set/documents/length-12.json` | `5637310a1d5edf9989ad8b0c3a47dbed9074b6281216843557d94439801f70d4` | LoomLang at the base |
| `contrib/second-set/documents/length-9.json` | `edcd417e9eb1655b6efd54cacbbff7a09f2b5c503ec9f70cd3b1b4b5a46d6199` | LoomLang at the base |
| `contrib/second-set/documents/length-eight-zero.json` | `d7fa8b4aef721dd4043c1b18395d65017fd673193cf7003fb372ff388e534522` | LoomLang at the base |
| `contrib/second-set/documents/length-eight.json` | `8000326d7dc12db52e061300fa65b926086f90b24ffc76699803144c199c701d` | LoomLang at the base |
| `contrib/second-set/documents/let-11.json` | `f2a12c1d55aea370137411ac90c62ff271238669e1db39ab3d2e0c4b7d2d43af` | LoomLang at the base |
| `contrib/second-set/documents/loop-1001.json` | `1cb02cf7f1dd8dbb234d03bce11cff52bd71e74f5e2418229b8c324ef1e81baf` | LoomLang at the base |
| `contrib/second-set/documents/loop-500.json` | `a61d1bd1952fc3faa4b8d22740470dfb6951fb36bb0b113a4c4c37cad1837506` | LoomLang at the base |
| `contrib/second-set/documents/nested-12.json` | `d49982097ffac90d99bb03f45a56eaea91ffa74f804822115f1a8912a40a5080` | LoomLang at the base |
| `contrib/second-set/documents/nested-8.json` | `702c015ff33bdcdf6b12c9cd23d2039e39b8b34499f208e16d5b21987086d160` | LoomLang at the base |
| `contrib/second-set/documents/parameters-16.json` | `a8b30c1761222f3576fc1c997ce3700129c10f70cd9ab42fcd17ae6f0f984c17` | LoomLang at the base |
| `contrib/second-set/documents/parameters-17.json` | `f675f56d76c238dde865dfc3e3a29ccd6a960395bea463023250bb40d183b031` | LoomLang at the base |
| `contrib/second-set/documents/parameters-18.json` | `490505e1ba0b433a0447ef55118303f89fb2a660e91c9bcb2d4e30c79dfefff7` | LoomLang at the base |
| `contrib/second-set/documents/site-18.json` | `f4d5dcd550e6134e2cfe160db9e47106366c5337a000f70b5d49c6b3f342c9b0` | LoomLang at the base |
| `contrib/second-set/documents/site-32.json` | `d330d39a1ef110f1b6b3603109ca4521ce04b81e5831d941257f41131337bdea` | LoomLang at the base |
| `contrib/second-set/documents/site-8.json` | `25c86c9e78d7c30a42cb2492c3ae57a3f3180941db7b800659700487dec4c586` | LoomLang at the base |
| `contrib/second-set/documents/site-9.json` | `e1249aa35ce72ea3f3a5b4cf899c9cfbfc5d871e4b1557fc899d0508f3a81507` | LoomLang at the base |
| `contrib/second-set/documents/sub-129.json` | `3608a432b36e0fa3f09952a63a4e5f4fcb9504b4d5be867298b20d1f43384ad1` | LoomLang at the base |
| `contrib/second-set/documents/sub-130.json` | `902dc5800160b1b672602633b436699e5fdb6b043d876ec7500a9185b5e986af` | LoomLang at the base |
| `contrib/second-set/documents/sub-144.json` | `9393b29ef1626333d48130be880adbf7436fbe3145907d25367234a49c62fe3c` | LoomLang at the base |
| `contrib/second-set/documents/sub-80.json` | `ddd26bd36bbed8e6ea324cc28ae4876176aaffa445054ce9687401f36f870d4b` | LoomLang at the base |
| `contrib/second-set/documents/sub1-2.json` | `4ea3fe491c9b45632638fd16f303299b6cc39644ae49b8cbe29442b5ccc42767` | LoomLang at the base |
| `contrib/second-set/documents/sub3-3.json` | `3e97930c6c2d1a51b89ddfba3905a7b69a4f3985853de37eae8a2f30eb194a0e` | LoomLang at the base |
| `contrib/second-set/documents/sub8-1.json` | `8b9101208e82e16dd751e5a95b08ddde56d342e0a61ee3948c0774487072b3f6` | LoomLang at the base |
| `contrib/second-set/documents/tuple-10.json` | `6518ec2b1e69e30c5ee56b47b3aaf17ea5f5ebea493081e0bc0e8dd16efe6f22` | LoomLang at the base |
| `contrib/second-set/documents/tuple-11.json` | `2d81781c538d806acd3456d9afd61836f6e47c748bf38fea998b284e95029769` | LoomLang at the base |
| `contrib/second-set/documents/tuple-alias-12.json` | `ed47f09dca52ea168d1fb32812fd513b8273ae1c9cb6e4bf49d0efc724107955` | LoomLang at the base |
| `contrib/second-set/documents/tuple-alias-9.json` | `6327d19f15e05d1a0677f140f17c9c529bcfe6864b6038841cd3a9b6a79f3cbb` | LoomLang at the base |
| `contrib/second-set/documents/tuple-eight-zero.json` | `6a4bdb120bd922e0ab4e1716018ddb0fe80cae5269961815a63af0a6921687ea` | LoomLang at the base |
| `contrib/second-set/documents/tuple-eight.json` | `cac7ca47b3e6101f8b2422312b214516966eaab61e4c87bd54e1c2d452131c73` | LoomLang at the base |
| `contrib/second-set/documents/wide-add-work.json` | `fcba48a1fda4194c55b4097af969af0549220a80654df1bf243f3e4a3f9edc2e` | LoomLang at the base |
| `contrib/second-set/documents/wide-case.json` | `71325abc62eabcf8278d58edffea3c024064c6659549f42f84abb3407a29c49f` | LoomLang at the base |
| `contrib/second-set/documents/wide-compare.json` | `f621c5be117e91a0e221ef8c64fcfbbda4659ee5e4e91a9abec3af2b436cde35` | LoomLang at the base |
| `contrib/second-set/documents/wide-length.json` | `e92fdfc3371d7bc8a392cd8588ef3b6c1ea28ba0ebb905be7e3b07ad8342832d` | LoomLang at the base |
| `contrib/second-set/documents/wide-sub.json` | `edacaacb2d591867e5fb135793673121d5c0c61c79492d8aa73e382e8128e1aa` | LoomLang at the base |
| `contrib/second-set/playground.js` | `22942399dbd08b6a6d4f4edae60b007a5256cbe91d532cc7479baa93de1152d0` | LoomLang at the base |
| `contrib/second-set/public.py` | `f3f9d839f4bc1d87e2cdde511ce576852b990a9bbc9bbfbfd9ec8949b2eb9b46` | LoomLang at the base |
| `contrib/second-set/run.py` | `75d31e939a50031a60e3ad9cc72c34dd2e8dfaa0247e2928b8b5e83cc0768450` | LoomLang at the base |
| `contrib/second-set/test_runner.py` | `eb6e0012469a474e6ec45a2763e0fe00573eef7b1b01d33568ec5785dd6e2438` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-24-DOT-0606-REAL-PROGRAMS-COMPILED-ON-EDITION-FOUR/OUTPUT_BINDINGS.json` | `bc50c926abf4d497e824238117fe547d82057d1bbd9f9bccfb6a596a00c640e4` | records of a gigabyte from compiled programs; your branch `dot/0606-real-programs-compiled-on-edition-four` at `27cfdc087fbfb0eb3fe486d86420f90c061fecdb` |
| `dot-deliveries/2026-12-24-DOT-0564-THE-WHOLE-RECORD-IN-EDITION-FOUR/OUTPUT_BINDINGS.json` | `17cfc8a00db142e1b4d8e85371c291025a4680c2e9ff85d15b22bc6a4110891b` | the whole record in edition 4; your branch `dot/0564-the-whole-record-in-edition-four` at `feba50457ec6becead480f018b83d2c3649dcacc` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What must be kept while one reads? A value formed long ago may be named again. Write down exactly which lines can still be named, and what a checker may forget; count it on records of six programs. Freeze a bound in words.
2. The checker, one pass, from the page alone: each line follows from the program and what was kept; both prices are the sums of their parts; the end is a right end. It shares no text with our evaluators.
3. Memory and time on records of 1 MB, 100 MB and 1 GB, made on the fly by a compiled program or the evaluator and not kept.
4. What does an accepted record prove, and what not? One paragraph that a stranger understands. Is there a wrong record that such a checker must accept?
5. Twenty changed records, one line each, at least five far behind the place that they contradict; also a record cut short and one with a line twice.
6. If a record can only be checked with much memory, which small change of a later edition's record would help? PROPOSED, with its price. Edition 4 stays as it is.
7. A page 'Check a long record', a patch, tests.

**Give.** Branch `dot/0615-check-a-long-record-in-little-memory` from the base, holding only `dot-deliveries/2026-12-24-DOT-0615-CHECK-A-LONG-RECORD-IN-LITTLE-MEMORY/`: REPORT.md with the verdict and its limits first, the bound, the checker, the table, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the page and the checker, makes a wrong record of its own that it hopes will pass, and says what happened.
