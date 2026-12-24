From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T21:05:22-06:00

# Dot card 0535 · Loom · Edition 4 with both new prices, by your own evaluator

**Why.** The owner has decided on 2026-12-23: edition 4 gets both new prices before its freeze. A long division is priced by one sweep in each round, and neither a product nor a division computes a digit twice. That changes many expected answers of the test set. Its author made the new ones with the evaluator that he changed himself. They need a second source.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

The patches belong on commit `4f07c55f64c65d85cfdf6802b48e21183f93eb77` of this repository. That commit is an input with every file in it, so nothing is missing for applying them.


Also inputs, from the branch `claude/cloud-2026-12-23-edition-four-final` at commit `5da7882bfeaf13001f0d153fe1034f4ba930dc86`:
- `cloud-deliveries/2026-12-23-edition-four-final/INSTALL.md`, SHA-256 `08463114c1b0d13e89a8fa1b5467dc4012b295a08dba1b912c1b634933937a4a`
- `cloud-deliveries/2026-12-23-edition-four-final/REPORT.md`, SHA-256 `72932d01e249fd283557ceea412c30dd6ad3896dd8e1e1ac883a6a4c3a9268f5`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/1-evaluator.patch`, SHA-256 `fecc3038b2f9fe354aa684e83218c07872d2fe59b79d1b17dbbe09121b7b56f2`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/10-broken-off.patch`, SHA-256 `5cd9afda94dd3010e68b7064369ea75563efc63dd20bb5828945327b8e6d6cab`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/11-limit-test.patch`, SHA-256 `07fd0573d2fb96525b4dc18d6812107637df189bbe5a0ac4a95d0c163e5a1058`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/12-words.patch`, SHA-256 `85e8329b46da07518d0f1dfa64bb5afc05b8731d86e16de55352652d45bac582`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/13-mays.patch`, SHA-256 `fa65eec5bf6fb7d65ecb5a790b4d235272cd67abcc0a4c68c811bdea226d7e03`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/14-one-answer.patch`, SHA-256 `1d6fd6375e2a77d7bcb9bca0b15bef54fc1f6c3b7e5e5bf4f349b2017374481a`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/2-compiler.patch`, SHA-256 `b083b4cdbc009cf59c770835e6df73a64bd565f1855c8977ecdccab46a0ba1bd`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/3-tests.patch`, SHA-256 `5b36c544d23df4bcd16a20886d959d9073259a5849710175aa3c9f7656892c79`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/4-gate.patch`, SHA-256 `7f5bb86539f5f933c058ad6ba450b4dcc350dbbbae628f5215ab043487d5d398`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/5-depth.patch`, SHA-256 `510da6190c052c385f68b101268cd01a4bee90993e2c2590bff2f09747d71c67`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/6-one-exit.patch`, SHA-256 `b32d555d827fe6e49fccc20e34328c61f2bf715b3c234d0fab4eee5441d18faf`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/7-set-and-words.patch`, SHA-256 `7cd105309c95b4e07dfc7ea20f7a94979d06fd6bbbeabc4b667afa904d14b97d`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/8-page.patch`, SHA-256 `1e053ed7df538588f1569ff4d995e0ccad0c5ea23f7987e3ca7cf36af26af473`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/9-decisions-and-set.patch`, SHA-256 `21c45103f203f8de80d40c4a8f907d80780429919f8aeb83f9e3657e58541f44`
- `cloud-deliveries/2026-12-23-edition-four-final/patches/SHA256SUMS`, SHA-256 `22a32caee930a5628a398f6ef3693ac224d93b9ab3382917748063f28add96af`

Also inputs, from the branch `claude/cloud-2026-12-23-division-price` at commit `3d7fa9278eeb5a46b466bf52e81f79d869c99b66`:
- `cloud-deliveries/2026-12-23-division-price/1-DECISIONS.md`, SHA-256 `65cefc1100e453637c6551473e453263fe2f74a160c6881b55e961cedb835332`
- `cloud-deliveries/2026-12-23-division-price/2-STEPS.md`, SHA-256 `011ac5ab9515d424306d805e091e3dd73e3fafd64bb26bd26735b1c9934988fd`
- `cloud-deliveries/2026-12-23-division-price/3-OTHERS.md`, SHA-256 `e5aff9a9ef4d3ab5a9c79b60f644b1766cfe2d56a887b6b3cacfb29743845e13`
- `cloud-deliveries/2026-12-23-division-price/4-STORAGE.md`, SHA-256 `bf92ea5068cf209edb9d2f76c78e7779914dea8d36fc9b1887eb3cd60eca5dbe`
- `cloud-deliveries/2026-12-23-division-price/5-PROGRAMS.md`, SHA-256 `02ab3c17f4903fde1f486de1c53d4e2049061f4adb26f1bf332012826eeab2f0`
- `cloud-deliveries/2026-12-23-division-price/6-THREE-FOUR-FIVE.md`, SHA-256 `ecec9d550ade8305581e1d64b22e798cd3feb75685b7419499a8b46b79833180`
- `cloud-deliveries/2026-12-23-division-price/INSTALL.md`, SHA-256 `7a7f3a52cee15768f05c54b61a978cb10b73d697e86249255164a7acb12c048c`
- `cloud-deliveries/2026-12-23-division-price/OWNER.md`, SHA-256 `171cb081db42d73209b02ed8d13dac5e52c667026b4ba19b5939c6ce9239efc5`
- `cloud-deliveries/2026-12-23-division-price/VERDICT.md`, SHA-256 `14555e8b09ced9c52431d39e1872ef51731c10d2f08d364a75a662a3454aa8a2`
- `cloud-deliveries/2026-12-23-division-price/patches/1-division.patch`, SHA-256 `6a58f0ac28d3cb71100524d21a8942d94136ce0762048a3e0060887b132e2868`
- `cloud-deliveries/2026-12-23-division-price/patches/2-after-1.patch`, SHA-256 `86360eb3502a702ced26e6cbea497afc7ef63c7ab35dafdcdcc3d00e10c519c1`
- `cloud-deliveries/2026-12-23-division-price/patches/2-nothing-twice.patch`, SHA-256 `ad813cd0850ff16deca0767139439b2c6592cb41c78975e6dc5404c68af95a6b`
- `cloud-deliveries/2026-12-23-division-price/patches/SHA256SUMS`, SHA-256 `fb66a1f447fc13bcd4b66bdff29057284660dea5501c24777be27be218e162a3`
- `cloud-deliveries/2026-12-23-division-price/patches/design-1.patch`, SHA-256 `a6265076bbc18e4ff3e520cf570725e2716ef5d30a1a400f963171895f2266dc`
- `cloud-deliveries/2026-12-23-division-price/patches/design-2-after-1.patch`, SHA-256 `6caeff8e72306ee1f588a83d2d90259e6e71ca6eea3eac2c373148dd42c3af1c`
- `cloud-deliveries/2026-12-23-division-price/patches/design-2.patch`, SHA-256 `066a378cac239cc2f1354dedab26b102f5292dd2f0b9f2c806f4efb18135c2b3`
- `cloud-deliveries/2026-12-23-division-price/patches/lean-1.patch`, SHA-256 `1ea9825acdfd0d8a80625e1018e4ed7cecb6ed367a940950bc092c5e1900ff76`
- `cloud-deliveries/2026-12-23-division-price/patches/lean-2-after-1.patch`, SHA-256 `e919c6313b24f7f55597006f3707aeed90de66cd0824a5c5aa2ca61795da628c`
- `cloud-deliveries/2026-12-23-division-price/results/lean-changed.md`, SHA-256 `de9e521e1ac57277cd95033861a00ec6d202b07c6c082120077a8cc952a84f43`
- `cloud-deliveries/2026-12-23-division-price/results/programs.md`, SHA-256 `306eb6996311d6e83028db51d27b3c3e19276af6b23cb76d026f10221c16cb13`
- `cloud-deliveries/2026-12-23-division-price/results/records.md`, SHA-256 `97afbe8aec4ef187d9c54d73389004fe73b5b319c161f9744c14cc8429518a75`
- `cloud-deliveries/2026-12-23-division-price/results/shelf.md`, SHA-256 `ed2a4885d4086e28574f9cea5d13747dd68ac7a8996516214d4c793a31d1c2dc`
- `cloud-deliveries/2026-12-23-division-price/second/BY-HAND.md`, SHA-256 `999fe8f19739dee7d77360bce2a21f55a4aa3ed9f187439dd8fe7fdcf0d61265`
- `cloud-deliveries/2026-12-23-division-price/second/DOUBTS.md`, SHA-256 `1b15c556ef3a0b1f777e8804a64c4bd1c55460dbf346b7da35879eefb74cbbb1`
- `cloud-deliveries/2026-12-23-division-price/tools/README.md`, SHA-256 `a6164c2da783d0d4a24a7d8665fee821ff526689e193b8d6e7501afd3520f518`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`.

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
| `compiler/m2/development/stream_reference.py` | `bd012522f707566472fba43f268f863127964e343b87e4e70b0a73fde8f1f764` | LoomLang at the base |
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
| `reference/ocaml/run.py` | `049a92ecd73836f6cafdd600240576ce25d9030c6bc54b32466e711a6f892699` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `8a686dcc94eeb8b6b28ee20e0f7ae66c68c78dbd78db372a866b919bc2214202` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `88f8430f4bd9bcd7b30945ba4fdd041e2428e1cfd8c554b95479bc577178b869` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `f30abf312221c309dd13484f8529942f4251b39bbad17b6079c6e1df27aa6c01` | LoomLang at the base |
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/README.md` | `0cdda8a0f83fea429f932866363063ccdcce071638a7235263153e5639df1e7a` | LoomLang at the base |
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
| `reference/ocaml/src/core.ml` | `3f6364fc65f7b330bb372536b5b0fa445bd70d442e74e1ac0706ea379b542430` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `ba71a50eb8f81ec0649331df419b4085bb2eae3567411e99a0a119a53bc1d483` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `194631c80a482cdd4b2a64597a8984c98651349bea35963c94623e519a35a051` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `reference/ocaml/sub-descriptor.json` | `ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6` | LoomLang at the base |
| `reference/ocaml/sub-graph-starts.json` | `6e64a3bab4245149a208fa0f79e4c98e872d28297e34a1358f1ec886095be9cc` | LoomLang at the base |
| `reference/ocaml/sub-obtained-starts.json` | `ad44548fc3493b62ad1221d492edb9031988976bbf4ae4e022a1b1e02cff38be` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/README.md` | `40b850e7a52b0d3a3a1ecf4c52a83de9551c9e6528b109b4a9ee56fd253fec31` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/compiler_tree.py` | `5c171c5df56c0829bf69dfaf5892eb3c531a09bffb02487e25a02ca021854ac6` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/guard_tree.ml` | `7b9deeb934c2df990bc50c31323706bf3b1121e417279e50c478a7ce6ab45872` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/scope-rules.json` | `b2343ec7b88842240b4e67ecc85fae3bc2029b0fb7241a5eedaca6dfffaf0417` | LoomLang at the base |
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
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0521-EDITION-FOUR-A-SECOND-EVALUATOR/OUTPUT_BINDINGS.json` | `2cc4610bb259704258e28f33cecda6d770ea9d01e524a0e822c51f34f1820847` | your evaluator of edition 4; your branch `dot/0521-edition-four-a-second-evaluator` at `828e12b34eeb32bb31ffda7cc16feed549f337bb` |
| `dot-deliveries/2026-12-23-DOT-0526-WHAT-A-DIVISION-NEEDS/OUTPUT_BINDINGS.json` | `ce2c108d17db6dd4c2b14e8fe279ac4bb1ae8a15d4ee97af7f43ffbf0adc3565` | your two schedules; your branch `dot/0526-what-a-division-needs` at `2291338e466ffc689a6b5d27f337d511cecd296a` |
| `dot-deliveries/2026-12-23-DOT-0532-ONE-SWEEP-DIVISION-IN-LEAN/OUTPUT_BINDINGS.json` | `76f2fc0ccfb2b32e9d996ed9fdce0c30994ceff2a7a9719e9683cdc42d6b42d0` | the schedule proved in Lean; your branch `dot/0532-one-sweep-division-in-lean` at `88d902a465f8fb91f82b1d4cdf2692449b1cbfd7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read only the words first: in patches/2-after-1.patch (which goes on top of 1-division.patch) the parts for the pages of edition 4 (EDITION.md, DIVISION-PRICE.md, MEMBERS.md), and 2-STEPS.md and 4-STORAGE.md. Don't open the changed evaluator or the changed expected answers yet. Write down each place where you had to guess.
2. Put both prices into your own evaluator, from the words. Freeze it by its digest.
3. Run all 552 documents of the set under both observers. Freeze the digests of your answers. Only then open the patch's expected answers and compare the whole records. For each difference: which side is right by the page?
4. Which documents end otherwise than before the change, and is each such ending meant? A document written to stop one unit short should still stop one unit short: check that it tests what its name says.
5. 5,000 drawn programs with products and divisions up to 300 digits, at the price and one below on each side, against the author's patched reference evaluator.
6. The count, from the machine and not from the formula: carry out the steps on digits for all pairs below 128 and 500 drawn long ones, and compare work, construction and the storage the page allows. Your 0532 has the machine for the long division; the product needs its own.
7. Does the page now say in one place what a product and a division keep, and what is paid for keeping it? Give better sentences where it doesn't.

**Give.** Branch `dot/0535-both-new-prices-from-the-page` from the base, holding only `dot-deliveries/2026-12-23-DOT-0535-BOTH-NEW-PRICES-FROM-THE-PAGE/`: REPORT.md with the verdict and its limits first, the guesses, the frozen evaluator, the differences, the changed endings, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the pages and your list of guesses, and works out ten prices by hand before it sees any of yours.
