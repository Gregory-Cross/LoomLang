From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T17:25:32-06:00

# Dot card 0509 · Loom · Two long records, compared to the last byte

**Why.** Soon a compiled program will answer a real question with a record of 50 to 300 MB, and the evaluator will write its own record of the same run. The answer is believed if the two are equal to the last byte and both ended well. compiler/m2/development/stream_compare.py is the tool for it. It has been read, but the whole tool has never run on Linux, nor on records of this length.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Work on Linux with the workshop. Where the tool needs Windows, bind that part by a small file of your own and say what is then not tested.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `4f07c55f64c65d85cfdf6802b48e21183f93eb77`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/development/a1_analysis.json` | `f8489114ba8216cfddccbf2c90d1e799f06a01df02668d578332bff7743965e7` | LoomLang at the base |
| `compiler/m2/development/a1_analysis.py` | `445782f32884a317d6b5e87df9f170136ed0a7cf4cae1e932e42611130afced2` | LoomLang at the base |
| `compiler/m2/development/a1_case.json` | `fd658ef1552cc44049ad41b5d0c95a40de5baafa08eb7dba1b82ef5eab34c855` | LoomLang at the base |
| `compiler/m2/development/a1_case.py` | `943fce1cd99a1524d00777941c24455e1ef2284e4c915bff0fb8b9839ea3f2bb` | LoomLang at the base |
| `compiler/m2/development/a1_charge.c` | `399806b1d05fb25e19c4004a57db9bcf2fab465eee3f8056bb1dcc1ca97c2f6f` | LoomLang at the base |
| `compiler/m2/development/a1_charge.py` | `09d6b0ed17c310b411d852f1bdf2e8bd3e176da3cac5a6f9343385604e290251` | LoomLang at the base |
| `compiler/m2/development/a1_checker.py` | `ee5e424df9cf0e24d06832b378c11a57a90efab19d6c71c429668c92bcde0969` | LoomLang at the base |
| `compiler/m2/development/a1_compared.json` | `20a6f6c414a7068101a74e66a153eb1c6ac2180d98786ea266a123a1f0bcefa0` | LoomLang at the base |
| `compiler/m2/development/a1_compared.py` | `33a794a14059a1438ef67bc85349ce6781a72d2b04aeeb540d0c3c810987f8ee` | LoomLang at the base |
| `compiler/m2/development/a1_differential.c` | `ab5ffc3aa8480f06c8f1ee6fcdf8feb80f80280eab175e50d71df1bfeb14264a` | LoomLang at the base |
| `compiler/m2/development/a1_differential.py` | `7195b49089803568c895b0430cf8cfe8a91ac0939a6db39cf9219c4c7034e0a1` | LoomLang at the base |
| `compiler/m2/development/a1_e2_rows.py` | `b7e0bcbd14d4603da6506a5cc28756f68a06db14c76b456a0ea7f2ba94d482d0` | LoomLang at the base |
| `compiler/m2/development/a1_e3_rows.py` | `e654c20b245574ba47a0fada00220e4dc5d4b0ca28b5137dd986a19f34e4d1a1` | LoomLang at the base |
| `compiler/m2/development/a1_form.py` | `cee34cb1395f37ee74d682fa2944e95058523f5975c64c5b5d9facb12940aa1e` | LoomLang at the base |
| `compiler/m2/development/a1_frames.py` | `5118429a73314809390f2e290b6edee44a359ef51aafc0cbf7c4e582de05fb77` | LoomLang at the base |
| `compiler/m2/development/a1_jumps.json` | `3787b05a47d155dd038e9dac51fec0998f13d9dde8e7fbec4a43482b3516ddf0` | LoomLang at the base |
| `compiler/m2/development/a1_jumps.py` | `50111ed24c70e1e20cbc69715e05ef3f93c5ef2c8e63b4b87b73af0d07291c53` | LoomLang at the base |
| `compiler/m2/development/a1_kinds.py` | `609da80e5bafc5c3eedf58c005109bb2ae8eacd2c0fbf418e0fea2f14f07c4d8` | LoomLang at the base |
| `compiler/m2/development/a1_log.py` | `1bac77b4165019a26784255a6ef11abe0f8526fb10dc527c7463e29d3db71db2` | LoomLang at the base |
| `compiler/m2/development/a1_offer.py` | `4c61df73f8a336fb5cc466d4fa859b6379a47afae9273fe52ae966631118452f` | LoomLang at the base |
| `compiler/m2/development/a1_order.json` | `ecd1af179634c707b28c1b091e25f4018cf4c8bc29f2de8823aaf0135d9f213a` | LoomLang at the base |
| `compiler/m2/development/a1_order.py` | `464e8e978de2d925cd3850d269ac02f42f5fd7948b8232e8d72bc42bf59cc28d` | LoomLang at the base |
| `compiler/m2/development/a1_recording.py` | `61f11ccad53a6864d902357103280b4598487e1e8cb83ddbf54e260a3fbc368a` | LoomLang at the base |
| `compiler/m2/development/a1_release.c` | `d79bb2a3c540cad31aba41c2abd0ea9358418dccd728cfe88f9826a2f7d263e4` | LoomLang at the base |
| `compiler/m2/development/a1_release.py` | `6010902f4f075918c9c3ba323a3f51d65cecd680f430b7211dc9e4c5d576797b` | LoomLang at the base |
| `compiler/m2/development/a1_rules.json` | `148ede8b25e99981c7d006e2982daad084663d1535ac7dd7c23ad508b87024b5` | LoomLang at the base |
| `compiler/m2/development/a1_rules.py` | `fb61c124cab17f2274bd5809e4f5036b59f656ffa1d49df35865d3df76bdc1b4` | LoomLang at the base |
| `compiler/m2/development/a1_shapes.py` | `b43015e84129241a1470a7d5b478a95519e1835ee681097d95a9c04d90e562aa` | LoomLang at the base |
| `compiler/m2/development/a1_sized.py` | `eaa24f4dafedfaebbcedfd340dbf571a7ce66eda4c31d508945ac7495be1bd8e` | LoomLang at the base |
| `compiler/m2/development/a1_sparse.py` | `191698701524231792a71801b01ffa226c6e5d66a5ea6e23849274f11c5e5ce7` | LoomLang at the base |
| `compiler/m2/development/a2_record.py` | `89f1e8bf1e5edc3f36b7710a5b45390a55cd4a506bcf1e72d8c04cab7e055cba` | LoomLang at the base |
| `compiler/m2/development/arm_shapes.py` | `2c6f06ae9d047982379b46da46f4a92149db0cc79a3ff27f478c02ee96aba047` | LoomLang at the base |
| `compiler/m2/development/bundle_files.py` | `57ae0da9607506490786ca208e73e9143fa83c661f0b8b7a3e79c7dc549fc5f4` | LoomLang at the base |
| `compiler/m2/development/c_forms.py` | `ec766b0f45046b262268e364056b3d863c0d18fff4b57d5a02706d5320c40f03` | LoomLang at the base |
| `compiler/m2/development/call_shapes.py` | `47b70a603ce7f3fa2403405c2229996f83dca930475daec136d148fa95b78dfd` | LoomLang at the base |
| `compiler/m2/development/choice_shapes.py` | `11fb3d537ae79cbf1660c7be0253dfa0b6f39a653010b9d264cc7c36528a42e8` | LoomLang at the base |
| `compiler/m2/development/e3_offer.py` | `8d5d170805ccc3cc8efb6bccace1820f98c22e7e639227816a488cc4de68b1dc` | LoomLang at the base |
| `compiler/m2/development/e3_shared.json` | `b3a500b8ad3f5b876a962586c2d7d8aacc2e6bca5847cc56a176763a300bfc6e` | LoomLang at the base |
| `compiler/m2/development/e3_shared.py` | `4b989256ad686b426ca643a45e1bd6994db92a1d4ba0db76fd1f97dffaf6d236` | LoomLang at the base |
| `compiler/m2/development/e3_stops.json` | `29e0dc21262d1023a03c99875ff3f61ed85615bb17b765a1eba6900082dba3c5` | LoomLang at the base |
| `compiler/m2/development/e3_stops.py` | `e3dc343bd873d4a7c0dbe915bd671b74d8f19c88595c4e213c672420657753d5` | LoomLang at the base |
| `compiler/m2/development/export_shapes.py` | `73bcc25f0cc51937f9fb7c6e51e65b45199331ada8c90025514da0c73c502288` | LoomLang at the base |
| `compiler/m2/development/form_values.py` | `a17d9a8b335afde4a824a5d892304816b246ec13b70f536c8da28778a158b093` | LoomLang at the base |
| `compiler/m2/development/gate_trial.py` | `f8e0cd083fb39eaea67fb52c0a75ca6bd7f3c7ed11677fa13104946db2faee75` | LoomLang at the base |
| `compiler/m2/development/plan_runs.py` | `2ebde63331c7fb5196848c046a2d5af0489c137660c33641325eef695110b621` | LoomLang at the base |
| `compiler/m2/development/profile_names.json` | `368bca26c1c124be50eb58eddd470b918e8479e50f3902de841d2cf660e026de` | LoomLang at the base |
| `compiler/m2/development/profile_names.py` | `cff296ca7875f7801f3ccb17eb6b8d0acd9d64afcf3cfee7c7a01e9b6225ef11` | LoomLang at the base |
| `compiler/m2/development/reader_movslq.py` | `28642dd0bb6e39520bc2ad045eff8e3752c6418932f9c8fd84cabbc97a648716` | LoomLang at the base |
| `compiler/m2/development/rule_shapes.py` | `468af0d2c8fda5435430b0f16c1db65dfc6d0a47ab287bda861606f90aa3ea21` | LoomLang at the base |
| `compiler/m2/development/runtime_finds.py` | `403b84d4c35a3d1a28455ae811f048b31b0cacf49cc234c25101472d71c01dd7` | LoomLang at the base |
| `compiler/m2/development/stack_report.py` | `c8120f3b4bfbfbe3c077745b7df6cd275e8145df96eae5935226d4f0391a517b` | LoomLang at the base |
| `compiler/m2/development/stream_compare.py` | `03eac2ea9eaa42b29a68e3307830b5189bd9a6b372b1f5df7f09e166918ef864` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.json` | `fbb1a0a68047ad1601dd20be6db7e1c933aa414db8fe4003903012b3533a6fe5` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.py` | `2a52dfc255a89be75b8b8a76c5ef9bcba89574fa325ec23e2361868c655f8e51` | LoomLang at the base |
| `compiler/m2/development/stream_reference.py` | `bd012522f707566472fba43f268f863127964e343b87e4e70b0a73fde8f1f764` | LoomLang at the base |
| `compiler/m2/development/strict_labels.py` | `eb1568c58dd1b499c34d23c564b619f2f93830a148f9f7b314751d3ff5efa833` | LoomLang at the base |
| `compiler/m2/development/test_a1_import.py` | `8e9140694407d15c4dfd165ec8c9b6a246f1070a40405d93776526cbd7818b32` | LoomLang at the base |
| `compiler/m2/development/test_a1_recording.py` | `5db658acd04a7d0b00f45ec7bb456454e716a0036a1592415acefc47e9219b2f` | LoomLang at the base |
| `compiler/m2/development/twins.py` | `1af205ce75f66e79596b308024b18a2bbcfc3dd9efe122824138096cbdefd081` | LoomLang at the base |
| `compiler/m2/development/twins_anchors.py` | `75fa0872f9ff8b73f5ad863e8a09e37b048a6b4f47a0b1c9ff94a6b43a180278` | LoomLang at the base |
| `compiler/m2/development/unit19a.c` | `02357df24a104d3af200b1e4b0bea78a8a2c1d615e6d3bb6c3e4dfdaab80f954` | LoomLang at the base |
| `compiler/m2/integration/child.c` | `86da54b3a11120fab59084b7b1ef4cde33063f9a41d86ed4e547c395c27c2d71` | LoomLang at the base |
| `compiler/m2/integration/m2_run.py` | `2945b3c89bf6404e02d17b6440f46f7d9dade7492a0d29b5dc91e216aa077cca` | LoomLang at the base |
| `compiler/m2/integration/p2_gate.py` | `728dfc1ede8f240b0b90ca59408aed6236daccdef9c939a801bcbbb9e67a86ac` | LoomLang at the base |
| `compiler/m2/integration/p2_gate_test.py` | `131411974d8d9876584c8e09c70d42079e956fbc59a8c07869d0f648ff048a5e` | LoomLang at the base |
| `compiler/m2/integration/p2_oracles.py` | `ca5fe7a6d20df3f99e1a6e0580c77a1bb795b0284282fdf375068de9936b3386` | LoomLang at the base |
| `compiler/m2/integration/p2_receive.py` | `4e0ded6337d056abea05ba7d2d909d8d5856ae1cdb0a6b4a9a0da27855cd3d22` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3.py` | `8139089eb7885c768ceff3ff7a07533f611df5ebcfcb604441879208c40742f7` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3_test.py` | `41953d750b119d6b39335ff9aa39ccc5e41e7cfe6093f0191d7f18bba532cd84` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_test.py` | `ccf8976aa1bb5a67eb0ae07ffa7830e924d597adae4d8532f7244fbce877064c` | LoomLang at the base |
| `compiler/m2/integration/p2_resolve.py` | `b3baa6d23ecf8241de4f67dbf6ce20c953a9b46a21e3dead7e66b2e734c323e6` | LoomLang at the base |
| `compiler/m2/integration/p2_runs.py` | `4a5a3112e445cd649e027db70f9c369dcf7abcd6f050491412603ed4114d4328` | LoomLang at the base |
| `compiler/m2/integration/p2_runs_test.py` | `8f3a3913dba826b288be85e6f4a812d2fd607d7913d59230728801a8687c9561` | LoomLang at the base |
| `compiler/m2/integration/p2_verify.py` | `d2cb78fb32ae1f5bb3472853c92a26e812957affc15349462818d0bf728a58e4` | LoomLang at the base |
| `compiler/m2/integration/p2_verify_test.py` | `ccf73f9024c83b7e7c158d579e3a45aac0d2619da324b4e0d87c0a5affa05554` | LoomLang at the base |
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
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
| `reference/ocaml/run.py` | `049a92ecd73836f6cafdd600240576ce25d9030c6bc54b32466e711a6f892699` | LoomLang at the base |
| `reference/ocaml/src/admission-sites.json` | `3efa130d80d150c954c2d93917ce3a28cdf090c3f7aaa5b03e9bd37eaeda7bab` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `3f6364fc65f7b330bb372536b5b0fa445bd70d442e74e1ac0706ea379b542430` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `ba71a50eb8f81ec0649331df419b4085bb2eae3567411e99a0a119a53bc1d483` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `8a686dcc94eeb8b6b28ee20e0f7ae66c68c78dbd78db372a866b919bc2214202` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `194631c80a482cdd4b2a64597a8984c98651349bea35963c94623e519a35a051` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `88f8430f4bd9bcd7b30945ba4fdd041e2428e1cfd8c554b95479bc577178b869` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `f30abf312221c309dd13484f8529942f4251b39bbad17b6079c6e1df27aa6c01` | LoomLang at the base |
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
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0502-LONG-RECORDS-READ-IN-LITTLE-MEMORY/OUTPUT_BINDINGS.json` | `8f59f2795a7161a0c7a1dc43e0cfdbac8db6ddfdfce8b5c2256ae80093998ba9` | long loops and your reader; your branch `dot/0502-long-records-read-in-little-memory` at `cfdae92d116e3e0ec1ad5cd03dc9e38c9e9ebdac` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What the tool promises, in your words, from its text alone: when does it say equal, different, incomplete? What does it do with exit codes, messages, a missing last line feed, a stream that ends early, a stream that never ends?
2. Two real programs that ran on both sides, at about 15,000 and 90,000 lines, both observers: whole tool, time and memory.
3. Twenty changed streams: one digit in the first, a middle and the last line; a line lost, doubled, exchanged; the end cut inside a line, at its line feed, after it; a wrong exit on either side, on both; both cut at the same place; both empty; a message on standard error; a member order changed. What does it answer, and what should it?
4. A block border on every kind of place: run the comparison with small blocks and see that nothing changes.
5. A stream that stands still: is there a time limit, and what is left running when it strikes?
6. What a person needs in order to say afterwards "these two were equal": the smallest note (digests, lengths, exits, digest of the start, of the image, of the evaluator). Write it as a proposal, with a digest for each 10,000 lines.
7. Patches for what is wrong, each small and with its test. No change of a rule.

**Give.** Branch `dot/0509-two-long-records-compared` from the base, holding only `dot-deliveries/2026-12-23-DOT-0509-TWO-LONG-RECORDS-COMPARED/`: REPORT.md with the verdict and its limits first, the table of the twenty, times, the note, the patches, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the tool's text and your table and looks for a pair of streams that it calls equal although a person wouldn't.
