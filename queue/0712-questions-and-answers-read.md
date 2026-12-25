From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-25T00:46:05-06:00

# Dot card 0712 · Loom · Fourteen answers about edition 4, read by somebody who didn't write them

**Why.** A page of questions and answers shall stand beside the frozen page of edition 4 (patch 04 of ten-places). It adds no rule. Before it is published a stranger has to hold each answer against its sources. You haven't written any of it.

Also inputs, from the branch `claude/cloud-2026-12-24-ten-places` at commit `9639e9f53b43e80084b9d8fb87e6ec5cb716283c`:
- `cloud-deliveries/2026-12-24-ten-places/ANSWER.md`, SHA-256 `08a04be59419a2979d80c0b877606fe6afab1652a6e85a2f432b4dbb03f60ec5`
- `cloud-deliveries/2026-12-24-ten-places/INSTALL.md`, SHA-256 `1f3f3f55cc6901a6b7e05ba6721fd67570e446eebfb3f72841732fc11aa3d2cf`
- `cloud-deliveries/2026-12-24-ten-places/REPORT.md`, SHA-256 `398302942f088f4f3bf3638ed26867c17de1d1ce47fea8795cc1be4f2fbf149e`
- `cloud-deliveries/2026-12-24-ten-places/RESULTS.md`, SHA-256 `658252dfacffc2cf6dcdd5d74ad990371744f0435bc24e1e2035fe401ba94a6d`
- `cloud-deliveries/2026-12-24-ten-places/hold.py`, SHA-256 `79e9e69a97b844a419c88409c180614ed31ce2f9a28258df3d02fd894b5412c8`
- `cloud-deliveries/2026-12-24-ten-places/messages/01.txt`, SHA-256 `645c5b8d68b748aa7c5291913b20f4948e8022fc0a92c4d572fbfe9f30522ffc`
- `cloud-deliveries/2026-12-24-ten-places/messages/02.txt`, SHA-256 `0ae9e4ba069250bd0aab66397c167b32ae7ffb324404ca5e0d8b7fcecfa6be70`
- `cloud-deliveries/2026-12-24-ten-places/messages/03.txt`, SHA-256 `beead54e06ef384fb2a6a551abdcd937d6cbf5e9cab85bbecb2ed162fdf308dc`
- `cloud-deliveries/2026-12-24-ten-places/messages/04.txt`, SHA-256 `481044a5a9439d2168b7e3188f24fde4c6ab7772b42c8a1a707aceabf74a693d`
- `cloud-deliveries/2026-12-24-ten-places/plant.py`, SHA-256 `576fe8d33c990b9369c0525a8981c9ba15a3518b613af01f14d1172aa2f19a27`
- `cloud-deliveries/2026-12-24-ten-places/series/01-attributes.patch`, SHA-256 `c2fff94d317ea0706e1c0dc2bef25db6d84528055d03680d908cd8c501fcba92`
- `cloud-deliveries/2026-12-24-ten-places/series/02-reading.patch`, SHA-256 `0193ef4a9ec2661f39541c0eb587764d9603b0fd53922d028f5ebebb10468592`
- `cloud-deliveries/2026-12-24-ten-places/series/03-second-set.patch`, SHA-256 `a3d15011b434c93ff2c8805f7d66677b837b0be8f9a60ac6b70848813a1d8dc6`
- `cloud-deliveries/2026-12-24-ten-places/series/04-questions.patch`, SHA-256 `7617852684614bf36b73ef4f52484caa3cbbd4d89195f79f42b8da8b3ad656ad`

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55`.

| Input | SHA-256 | Where |
|---|---|---|
| `.gitattributes` | `da15ebb571ee1954188b1e6234f8ae4b8efb95005138024bd62c4c5cca83008c` | LoomLang at the base |
| `compiler/m2/a1_compare.py` | `53c5aac9b8a19bd7efe40676ff7e52bc0864902cd5e941d898c5d20184b24802` | LoomLang at the base |
| `compiler/m2/development/a1_deep.json` | `4024ad5cdb916ecb768df541e2f93efb10d80d1832a83b90f412fb7e576ff347` | LoomLang at the base |
| `compiler/m2/development/a1_deep.py` | `2976066361b81c074ab9ba613e7aa82c53611390b63070c469d41f121cde15d8` | LoomLang at the base |
| `compiler/m2/development/a1_frames.py` | `bda964a445a0257081c52a6ade3f2cf03973147619849435641fae2aa3089420` | LoomLang at the base |
| `compiler/m2/development/a4_compared.json` | `ffc1b0e1726c02101ff16dafb5be4d50a4111813502fe1b7e9404fae00926b70` | LoomLang at the base |
| `compiler/m2/development/a4_compared.py` | `d44257ee8b62c1d7ff36fa48abadf86df0081d637acaf494e1a0ed81cbaf6c29` | LoomLang at the base |
| `compiler/m2/development/a4_descriptor.py` | `8c3a2f871e7a065956a53d4fa28e7bdd992a834f9086c803b8cffcea8d0a4dab` | LoomLang at the base |
| `compiler/m2/development/a4_ends.json` | `afb4e443752e96794680d92d8bbb8b9b4b55c5a82f2b2ef25588814936fe01b7` | LoomLang at the base |
| `compiler/m2/development/a4_ends.py` | `9315d8e37b28b30bac2c5c6479886a87efd8230c2077943e4e892fedaf05d7aa` | LoomLang at the base |
| `compiler/m2/development/a4_set.json` | `5d6f00623fe69539ee1b4bbe7b58b2ae4830f1148301c952c06338f49cc02559` | LoomLang at the base |
| `compiler/m2/development/a4_set.py` | `18ad7e13e73117d16228bc49ed65e79f42a3f948cc4b2cd6398d8358015ab97f` | LoomLang at the base |
| `compiler/m2/development/plan_runs.py` | `d12788e3b11428d7682efc7e5af4ae4d30a736661afa200f9f05dcba06c2b20d` | LoomLang at the base |
| `compiler/m2/development/profile_names.json` | `c93a850c1b1ad0d7aed92f5e59d9bfeecfb48c882000f378c798c25e0305329a` | LoomLang at the base |
| `compiler/m2/development/stream_compare.py` | `2b0e90500da599d94646c0099e8636158c2d99ef90b3b13fb4116b28df8cb672` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.json` | `3c24ecdcea05498509b4a3cffb3c93375a8381d365ec62cd4c096ec30d8a5efa` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.py` | `65c67f93f20ae70f82cde2a3e42ee907c0dd2e0e61444a251264bcfc111a67ae` | LoomLang at the base |
| `compiler/m2/development/stream_reference.py` | `d437cc3d96fdf4320937c69c6b641da9da87077943f5136bc7d130dcd6054dea` | LoomLang at the base |
| `compiler/m2/editions/E4/DIVISION-PRICE.md` | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` | LoomLang at the base |
| `compiler/m2/editions/E4/EDITION.md` | `f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d` | LoomLang at the base |
| `compiler/m2/editions/E4/MEMBERS.md` | `2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c` | LoomLang at the base |
| `compiler/m2/editions/E4/WORDS.md` | `f474b4aed9768679daa1783135d6d32668abd4553114c693bd4c4d7a6d25b7a3` | LoomLang at the base |
| `compiler/m2/editions/E4/checks.json` | `c350124aac464d1b6e79d8e7b21ab585c3f330826fde8ec68bda5c3dcb4f654f` | LoomLang at the base |
| `compiler/m2/editions/E4/descriptor.json` | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/KEYS.tsv` | `a5fb5c5ae2bd4bdb54ffa686b9a1f20d2da35af1cf85209428037c9a20154d70` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/README.md` | `1833206acaf298a3b69a8961dc9ef46d0f0ddccf23c84400a241a71dfc93b754` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/SET.tsv` | `79f49ff85beb7c595868e63b4024359494b15ddd6e4a7f95fdeeda06f802bc32` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/SHA256SUMS` | `0a681d84b911821461c73f33bf75b4cbf7c04ace1b1e81a289cb02fe1112ed18` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/expected.tsv` | `8500043343f7ca2bdb53dff8b1389b8be742cc2bd934bffe18788161b8ab17b2` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/run.py` | `e6e0dc356da4900b7f16c43a27101ef83293fd684185ebeafd8c41d57aed9965` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/run_test.py` | `4088e5aa7be8baea83695c8c45d860c6d2ed4fabc317088280eb440619d6f57a` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/starts.jsonl` | `dcdc2893adf19279eccaf5e978396340fc1924edccae3138acff575145f544f0` | LoomLang at the base |
| `compiler/m2/integration/p2_e4_test.py` | `e12d8f42b9e5f86d4fb041a980050d98c510a193833437928b16103667f282a6` | LoomLang at the base |
| `compiler/m2/integration/p2_gate.py` | `c0939be8fe9611cf731c32f8bf0d1b8b967fcd5aee87bb39a7da3503fca85d90` | LoomLang at the base |
| `compiler/m2/integration/p2_gate_test.py` | `f474839b33126f03d9f087acea501af50c26cc76923f87b82ab316e4bea68f6b` | LoomLang at the base |
| `compiler/m2/integration/p2_receive.py` | `780d899fa36af1c85ee158479b8d4c7232c4d2b5c8f234c790c724f29bc8d9b5` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3.py` | `5a23d5d43ac0f4214f8c2857ee35b90e0c36b97957d75e5cab684b96b9922a87` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3_test.py` | `b09ce1f03a48120a8047724f3841ea5e7f5519070f7dc1aae9323bfc700d9620` | LoomLang at the base |
| `compiler/m2/integration/p2_resolve.py` | `5e7e14295327cfe5fb1de038af7087c50b21e69052e3a2cdad2d5b17424e8ba5` | LoomLang at the base |
| `compiler/m2/integration/p2_runs.py` | `47f114f691670fb03babda9479a2dc1cccfe27158fd3cda37c2e454a7b3c07d5` | LoomLang at the base |
| `compiler/m2/integration/p2_verify.py` | `ceb0a719b4d0191079769a1fdda38b9516fdaa0da54e38b18d644607cf9ef4df` | LoomLang at the base |
| `compiler/m2/machine/a1_bundle.py` | `1b2c71441e93332bfe50e28a9842319a361f22f03656069072f21b253635f856` | LoomLang at the base |
| `compiler/m2/machine/a1_emit.py` | `b7b896872880e0120db5ac53cd36831390f03c51be1fbf5e537890379313f9af` | LoomLang at the base |
| `compiler/m2/machine/a2_export.py` | `72495cac0d48a9e0016f54fffdf3d69582a9af6cc43611a793d76def85354ac8` | LoomLang at the base |
| `compiler/m2/machine/a2_subject.py` | `d76228b13bb3160235b6ae93e72620e6aebfd72cfea6de945139ef6ce6ce277b` | LoomLang at the base |
| `compiler/m2/machine/arms.py` | `743d746bcfeafa9d345d851601dbc259e1b3c2749097fae1cb934f8c1afb6767` | LoomLang at the base |
| `compiler/m2/machine/calls.py` | `771dbfbe8b61a392765b801230db2ab246ba65054fd2f968a6d6610a0d8688d9` | LoomLang at the base |
| `compiler/m2/machine/check_image.py` | `d351aa3751dab53eaba25c9ccba510d2150b7728f52e02cdb2dcc7556eeee94f` | LoomLang at the base |
| `compiler/m2/machine/choices.py` | `13f14d691b491a9fc37ff45c8be41369f2a8e9351e169cc347c81cd275ca4da9` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `1ff656b458d1340276fc9d2de77d8b77255fbd9d574631867123023510f041f5` | LoomLang at the base |
| `compiler/m2/runtime/a1_analysis.h` | `3f6b79d3de4ddcef2be29489058df2c148740904a7ea692e46f76ba05cc30a53` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `2986f2e82bf1ea475146c567b19e951b092c76e613d62eebc547c01265b00792` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `4b352ba8efde2f8d5bf0afb1a768b838fbe5253fd4d8da91836d61b16a58970d` | LoomLang at the base |
| `compiler/m2/runtime/a1_rules.h` | `cdb22b704c6aa369e698a9683ceb04a79d655b11b37c404491bd4d2738601436` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `aade5b7fee52df9aab33d81d23d96899a59ade79d58c26f9f8407d2cec7921e2` | LoomLang at the base |
| `compiler/m2/runtime/a4_event.h` | `d58083eee8ededf1278d089a0b5bf88bb4bdf532397c5fc4c4b0d711310269c7` | LoomLang at the base |
| `compiler/m2/runtime/a4_nat.c` | `9ec7a1ed4e98b056ffaf1e8aa692c7072cd90e21506544a9d9e01dfd0e231461` | LoomLang at the base |
| `compiler/m2/runtime/a4_nat.h` | `d9434308d62b9933e7e9b6b41a8a292e7cbd41fff2b2e2e41f2d0e34222575b3` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `b8729ae80febd51fd5f08f8b3c3d2199414b13e43ba310bc94258d41f4ea3853` | LoomLang at the base |
| `reference/ocaml/run.py` | `56fb46c9aa5292b8c6e4c10a9b66a1625f58af60569d0233fb18b851f6e9c6bb` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `4e5e9da3dc19007a89d2451222cd3ec6d308133ba85702af93426a0f56c9b301` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `4e8f428b0afd9fe0d21f96fa429e531042ac59018714ce0284acf5ede729d0fd` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `9c6838848036f8c3aa758ccb81fe91880f999f15a1a1d07343b18733486a5b56` | LoomLang at the base |
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/README.md` | `1900f94bc09ad2fe9e16032901d3fd01a0db91ac6341a706fd0a642877706e2a` | LoomLang at the base |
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
| `reference/ocaml/src/driver.ml` | `ee74098629629bafa04313f0c20871f95aa0bebd7275445af6576a90cf3b95de` | LoomLang at the base |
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
| `reference/lean/E4/.gitignore` | `856a5174b618316ee15f3251a2dee366763c410b453bf1a2897607bb3473dfee` | LoomLang at the base |
| `reference/lean/E4/Borrow.lean` | `07b77e5a5ad285a5565eaa46106190aacda946a87354b878bb0f406713a085b1` | LoomLang at the base |
| `reference/lean/E4/E4run.lean` | `7f0695f4a0603a078934be8694b45989597d83c81ae8bdd3fda8e995e36f4746` | LoomLang at the base |
| `reference/lean/E4/LoomE4.lean` | `3585998093415b9bb5d09e9bb255ee6471b1ef62e65a4dbc00280b2d66d8cfdf` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Admission.lean` | `504626259c8669b270516c99bb49a334ea12afd3dce8962ad21c18b9e4f88174` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Allowance.lean` | `445318064fac8bcec882bde8290b4dd7b8a72a76c769daebbae1a13be926418c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Checks.lean` | `1f9ab6aeb405176bac3d8a704eee666381a1385c4dc0f64d1cccbbc42afaa5ef` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Checks4.lean` | `1e705b5f46ac99058a4e3aad16ade617ba960ea465df3759e488c6315cdbcce7` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Decode.lean` | `cf910bda5b5be21e86fc75228d6a72c9a298b5797fe49750adb280feb9cc0c34` | LoomLang at the base |
| `reference/lean/E4/LoomE4/DecodeEnds.lean` | `8fe70171235c3a4ac97535053b1b48cb7c98057443bcb0e1707dbe298628ddd6` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Digits.lean` | `a6b5474b8c1459839cf95ee02f298b8e5fd9cfc5c3fdef48360b9f019663dde3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/DivisionRange.lean` | `2e096c65e2aff821bd70ccafd3a164dd67589ec237c90ea66f9ec807bf064cce` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Entry.lean` | `6d62787e7b3da2c76b976fecaec066432e592ca05512df65e98083666a28c5d1` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Real.lean` | `4d221e3ce0a28b6d9f99e43a036e288e5dae9efb75acbd4321fdd55c885a9b84` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Record.lean` | `4abfab5920acb764153ba12762910d1ac54f40a0298a549d613853e660dcdd7f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Same.lean` | `a8d6b8564d0f8a93f435180e1f58d37873ebe969dd333e8fa25250a948ebfd57` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Text.lean` | `2492ec3be4bbd5386e53c11a95d7acdd864e847f2eb69b2e9a1d1b851e055eff` | LoomLang at the base |
| `reference/lean/E4/LoomE4/LongDivision.lean` | `a37ff5606031eea9b4598c705f32337682004d9380a67af2bb8e464b71015a78` | LoomLang at the base |
| `reference/lean/E4/LoomE4/LongProduct.lean` | `aefa992047386f3f9043544e58dd346d94f32c2329557cd5e126c2d2e1a6185b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Compare.lean` | `cfbd42ebca578956e80df7385fa4354332121e00174d4f493883507459e660b7` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Count.lean` | `2cbf9bc7b2e59a86f178b8030d4743e8bbc21e64c3ea09118c441bc892905071` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Faithful.lean` | `87f2a851b2d2de8c42567d582cf2119d82a27e3e28fa71496468ae02db425a44` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Invariant.lean` | `b302f0801a4554abc5df43844bc14aaabda22c90b519f90db08c52cff46dce40` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Memory.lean` | `1a16b79e7dda3d3ed2daf97e53510a7665de92630aabd54434727ee93234c37d` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Named.lean` | `8501ff594d274ddfdf1b040a2ecbb366f1d66bd3924002d10ef168daa0680775` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Old.lean` | `27b4d883e5548a6d992f7a7c6c0e7ab7d541e93409824f2be23afafb0ef21768` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Paid.lean` | `cc7467e14f1f5c3fd2fdbbd703b8a9b063cb60e200e4685682052742de75525e` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Run.lean` | `eefec88d8c676d61be5ab146e6715059ef355b9f9ce787577bb3a25e594cab65` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Translate.lean` | `cb9c42b63757a3ddca51a5b5366a51018323d331f2b6e85a7f8055871e36cfcd` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Price.lean` | `1e93649894bca38811ac79aaf866232e2c83d33096295ed5d95f45c22c3b3a0f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Program.lean` | `b462f27bd9ced317306530d3ffce8142dd9b3e89276e8cf46bf109597b3233d3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Edges.lean` | `a352255eaa3d1c383c32b82650afcf8670742f186ec948ec244739a12ddb74c4` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Euclid.lean` | `420e5a8a8e7fa930f2218f96a5ba8d2ce173c53ec61b8715b2b7f7a495e97960` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Gcd.lean` | `f91efd7886045354fb66e31794e987f199f106ce3c73d4da9197797e8397c18a` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Halves.lean` | `0b39641dd4812bd1f264c8fd955332a804dad2e60746b78c51d9f6b056c609b3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Lemmas.lean` | `f29e00ddd33e741dc064acfeb2b4e2ebc0e8cd226ac5189f08a5b02ee37ccb16` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Loop.lean` | `37ac2c435de592c04b65f432220acf7ed5112363c71c43841241c1ab354ceb5b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Parity.lean` | `311fe20255227162ee5a7e6822fcbb639239814151863d232604823746a4894f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/ParityWrong.lean` | `232eddf0ca42ab2fba01049d6aa82da6d69e7c6cdcdf3713348385145daf718c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Search.lean` | `4185c595af0c116dc0daefa13a2e8fa302155ea447312ec6f0a67cabaf515973` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Sum.lean` | `2f4be03f5f714339c3ced6c48913c6bd8413daa232865d391eede86084d00c2c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSum.lean` | `bc0d28506b60688e68a819eecdf1811924950eee826b2d3d9eae25208aa9fc4b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSumLoop.lean` | `a2edc9770ff0314a54db0e7acd4feea7c8f8539d13270ff33f82e4f223b47a0e` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSumWrong.lean` | `fb7580dd9aaf2b8d6b6ba7b4a95034ff93f13e1e158d5a159dee77dc7dde7705` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Refused.lean` | `6071d47d11eff5b11902db2181711e8317f1671821a8ba05781d4d54ed1fa0ff` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Renamed.lean` | `e5f872538efc7933081b0a48313aa7f1821919f890b2dbf8c71147f007501237` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Rules.lean` | `e2dcea782787fd8cf543e82c25f2b9f4ebbf2992588d91a6afcb2ef43d2b994f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Run.lean` | `33b03a17072dc6fc1622289346643dbfb8623b987c2d73567886ca2bba75f3f9` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Steps.lean` | `27e3059d2fc4c31e6185faf4773cb147cdac79897fc5773935f76d40c92b91ca` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Total.lean` | `9a5540b7bad67aa43ee97a51cb317573270b7bfe20a7c049c391343c91c46ea8` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Value.lean` | `8219cd5b8a0f39c9b02f9bef206aed39502bdae3bb784e10aa5156426a389528` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Width.lean` | `d71aaf696ca5d0a9e6a1b59ffb62d05e216d7d9b24600c2c17d9ac2eeb0f5d80` | LoomLang at the base |
| `reference/lean/E4/OPERATIONS.md` | `2b7d8128ff809db199e89f2481a43aee86a30592c7ac74c92adbc03ce239f843` | LoomLang at the base |
| `reference/lean/E4/README.md` | `85ac77e3748711600116ba4a816a8ed843b00314e11b552974ccd7b3ff01542f` | LoomLang at the base |
| `reference/lean/E4/THEOREMS.md` | `2149dff0878e4946ce441600629528f33676519bb4b2a4ed6def8761f5fe840b` | LoomLang at the base |
| `reference/lean/E4/Whole.lean` | `a3f6653d465c918cbff9394d0909071a960f7d090406688daee3a962a59f513f` | LoomLang at the base |
| `reference/lean/E4/checks/Audit.lean` | `801d85bc94d41eaf69d395570606d80c126344953caeb9a895d28c4134f42f55` | LoomLang at the base |
| `reference/lean/E4/checks/Beside.lean` | `a9e46b8ce49dc0eb1c7d82ed876b4b0f1bf7b669acced6424430c5c1b1b852d8` | LoomLang at the base |
| `reference/lean/E4/checks/Statements.lean` | `cb2c8977bce042b3c938a22920bf4ffe7a21676ff2d1f1b4c5e896e94a0eed70` | LoomLang at the base |
| `reference/lean/E4/checks/beside.txt` | `15c40bd49c1967493adfe0101e614832fadad27a4843b38f055c298f2030a16c` | LoomLang at the base |
| `reference/lean/E4/checks/build.py` | `74b30e58ccee651c143d26755cc96e2c4c6b63053e7a1d2c36ccfe265dab3580` | LoomLang at the base |
| `reference/lean/E4/checks/compare.py` | `ffa7ede112868c0c09ea959e08bb0a100c171a6d9517343652ad4d9a048ad7dc` | LoomLang at the base |
| `reference/lean/E4/checks/edition3.py` | `a09485cb8bb31468f399e83d485ec9288bbbee8f461d9d7b4d1ef0a82b2bc846` | LoomLang at the base |
| `reference/lean/E4/checks/edition3.txt` | `c8103f5aab14efeaf5863a06756d978f21926a74e29c268602786e0101425f94` | LoomLang at the base |
| `reference/lean/E4/checks/faults.py` | `bb333ce0f33ab91be9fee30ebe9f7f9416d9272e7ac0d01b6b0098e5b3693d6c` | LoomLang at the base |
| `reference/lean/E4/checks/fingerprints.txt` | `e24ecdcaf6c3c4fc5571ff31867c0be6700f61d29bf9d36997ab0c3d6e8e077f` | LoomLang at the base |
| `reference/lean/E4/checks/later-digits.jsonl` | `acba5c3d22675185655f55e3d2ec94abcfd6723b8074aa978b4c3472b67da665` | LoomLang at the base |
| `reference/lean/E4/checks/later-expected.jsonl` | `0d4c422140f8bf6cbd4bc72130596c027ee8f187cce17aeb25e1f4a1e8391b10` | LoomLang at the base |
| `reference/lean/E4/checks/later.jsonl` | `96b440f6e607532bd83e7ea0afa18688e0df3a6547a80ad2c33c4d7a10f2d1b8` | LoomLang at the base |
| `reference/lean/E4/checks/later.py` | `cc0b294edf47a10396006f1c61618f538c19a589286c489759d17ea8e03833ab` | LoomLang at the base |
| `reference/lean/E4/checks/pins.json` | `e8e3de09284b214b729d7bef801cd7bbd84d358b6f41c149851ae07ee7c6f0f3` | LoomLang at the base |
| `reference/lean/E4/checks/pins.py` | `b5ce306efec28531e29bc8df63a3f7e2223348caacb52459a87b575462de2e0f` | LoomLang at the base |
| `reference/lean/E4/checks/quotes.py` | `26fbfe1e8c596783250873ffd1cc7ab35b7b0fb71164c25dec30538f1e33ed7b` | LoomLang at the base |
| `reference/lean/E4/checks/statements.txt` | `0f0680c3e146b914c923e9139b5a51c13f11e70642edad36a5add1f2ce3d7629` | LoomLang at the base |
| `reference/lean/E4/checks/testset.py` | `5aa67ba2d2ae43a885db8366aede7457ff2f4d55ab9236e0dc4f056203bf0bbe` | LoomLang at the base |
| `reference/lean/E4/lake-manifest.json` | `2238a90bb735ec6ffc6c223310639ad793eff20066db07c46199d6e57cd01339` | LoomLang at the base |
| `reference/lean/E4/lakefile.toml` | `dfaa70fd4c9d1fa08c06aed4691c56e3f8ed70e2a3e2b850f9d8997471a14562` | LoomLang at the base |
| `reference/lean/E4/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `compiler/m2/editions/E4/FREEZE.md` | `039a042f50f1eeb88e9ce4e8d022af3a25359430a65a418674fc0b346d9c3e86` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/records.jsonl.xz` | `692141cbfefcd5aa12603dccf312fc7260403ba4b7bb68f475ea7c9359636895` | LoomLang at the base |
| `compiler/m2/development/e3_gaps.json` | `da0942c581f74abd6d7634a0ba7cc4565aaa56a5c3b5b87b25ff7e859ba95d61` | LoomLang at the base |
| `compiler/m2/development/e3_gaps.py` | `29e4f7feba3e222b0d872c793ad1876ea8ce0c5d34dcd1b9db63a555fd6942bc` | LoomLang at the base |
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

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. BEFORE you open the patch: read the ten questions in READING.md (inside patch 02, the questions without its readings A and B where you can) and answer each from edition 4's page alone, with the sentence you rest on. Freeze your answers.
2. Then the patch. For each of the fourteen answers: does the named source say it, is the quotation exact to the letter, and does an answer add a rule that the page doesn't have? Where yours differed: who is right?
3. Do two answers contradict each other, or an answer the page, the evaluator or the Lean text? Try each answer on one start document of your own with the evaluator, where it can be tried.
4. The words "open" and "no verdict depends on it": true each time?
5. The added starts in patch 03: do both the page and the evaluator give the kept answer, for the eight that are new?
6. Verdict: publish as it is, publish with these words changed (as a patch), or not.

**Give.** Branch `dot/0712-questions-and-answers-read` from the base, holding only `dot-deliveries/2026-12-25-DOT-0712-QUESTIONS-AND-ANSWERS-READ/`: REPORT.md with the verdict and its limits first, your frozen answers, the table of the fourteen, the verdict, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets five answers with their sources, not your view, and looks for one that says more than its source.
