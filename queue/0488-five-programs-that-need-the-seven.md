From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T15:23:26-06:00

# Dot card 0488 · Loom · Five programs that need the seven operations

**Why.** The seven operations (and, or, xor, both shifts, times, division with remainder) are about to be sealed. Tests say that they do what the page says. Whether the page is good to work with shows only when somebody writes real programs with it. After sealing it's too late.

Also inputs, from the branch `claude/cloud-2026-12-23-seven-in-todays-evaluator` at commit `03895b49a7f7d1fce3852343652f7af0dd1116ab`:
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/FOR-THE-REVIEWER.md`, SHA-256 `4057a324cfd209f026dbd5ab7765d484c2ccead3db97ff5dbc89d533c7178e25`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/REPORT.md`, SHA-256 `204d451088e6a25da4f44e25dc617752267e67c77e1f75c5b218e01b7692ef5f`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/blind/NOTES.md`, SHA-256 `002885def452a824d6c3a6fe283851708c928efd64aec4679e2cb0290d361277`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/page/PAGE.md`, SHA-256 `5706976a898b0ed89068a68417e86a8d983c858f73e3245760a4ed79372fe800`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-bitwise.patch`, SHA-256 `6d289ce4ee14c52e13540a76384f926582f2d0a2ae832af88544228e50c93974`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/1-pins.patch`, SHA-256 `ff7c6901f808f7008607530f8cbd080793c3f9cbfc9207765a6aff907f4840c5`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-mul-and-divmod.patch`, SHA-256 `3017b91bbff46b118b3d34902b0c52da64c25bfc2af872d4e2c6c4e3fd0f59cb`
- `cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches/2-pins.patch`, SHA-256 `28d8c972c9f04a4cad19bd815d29ea25b080f6251bebc6aad8d49fa9478aede7`

Also inputs, from the branch `claude/cloud-2026-12-23-page-and-design` at commit `efc4f88ec8ec772c1452417da025bc917815ad79`:
- `cloud-deliveries/2026-12-23-page-and-design/page/OWNER.md`, SHA-256 `4b5c926bb98bcb89492a314a67d06fad708798d61aefbcff99cf34b289505fe4`
- `cloud-deliveries/2026-12-23-page-and-design/page/PAGE.patch`, SHA-256 `4f75ac9eff86a00c95c716305e4c3689b0cbfdc248cf770f38b414b60ceaeef6`
- `cloud-deliveries/2026-12-23-page-and-design/page/SENTENCES.md`, SHA-256 `04041026781d1f004c200869c101a9463df9a2d506dbd4c1d7230d7e05572ca4`
- `cloud-deliveries/2026-12-23-page-and-design/page/twelve/HESITATIONS.md`, SHA-256 `cdee6c8249addb62a8f56bc6b7207605c189adb4fd3bafd9b07e0eaeae0d6dff`

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `1c991f7bdef09df5be6f1f88a443ec2d409f3684`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `examples/01-add-and-budget/README.md` | `f831137769a03237550c38fc0ddc9cd2a40feebad44e91d0c66d6eec90fa6cda` | LoomLang at the base |
| `examples/01-add-and-budget/answers.json` | `6e8413830763f7046007ea8b01c9643ce4a7ab2df1b25ceb27c14e691862af2c` | LoomLang at the base |
| `examples/01-add-and-budget/input-1.json` | `03d58d25bd91c1a99eb1c94b6506131521d597dd2ecea3a893624005c0938f2b` | LoomLang at the base |
| `examples/01-add-and-budget/input-2.json` | `0eac27d03ae0d0efded037c60ec45750e7985d5f6e085d6d93faaf02581fe50d` | LoomLang at the base |
| `examples/01-add-and-budget/program.json` | `e8efcc5e3bfdddfa9f61f646c356cf286a80195b494db793a31c3573a805ed76` | LoomLang at the base |
| `examples/02-larger-number/README.md` | `1518d8bdffc0e4e78addc88d1c517acbab55ab2d56a6a80c8a92e1f7b5aace7a` | LoomLang at the base |
| `examples/02-larger-number/answers.json` | `b30546ff89576dbb26fb12174a687ad1856dc9cd3461e638bf0709a998872461` | LoomLang at the base |
| `examples/02-larger-number/input-1.json` | `b81d20b0dac54d55aef25a722de9066a461f09704685e86f80bb32066a0dce14` | LoomLang at the base |
| `examples/02-larger-number/input-2.json` | `17fbe21ee3ec7204161c5761f1f73b42d65a2d8064480de997b9bcc65b023b10` | LoomLang at the base |
| `examples/02-larger-number/program.json` | `d58eaf2545ca3e0ab6faa4e2ca3293b47e8a9402f622dbfdfef430a44745b6e0` | LoomLang at the base |
| `examples/03-recursive-sum/README.md` | `3298a89190912db8c89b3a2076ec157c93c59ff4c8d019ce248e9dd823fe1d66` | LoomLang at the base |
| `examples/03-recursive-sum/answers.json` | `bdd784b389f16313201332b4b1055b9ba0333b5361fe3419eb555a1168d280d5` | LoomLang at the base |
| `examples/03-recursive-sum/input-1.json` | `592e97fda33ac26b4007e8d96abbd74f93d011fe9280c4bb1bb5337871df8f60` | LoomLang at the base |
| `examples/03-recursive-sum/input-2.json` | `1ef507c898a3fc3e0354d9229f29b27a99000b3c756f0d2b57f910fe814b7914` | LoomLang at the base |
| `examples/03-recursive-sum/program.json` | `d0ea1c4129890a88a489e905957acea30682fbcfd65996342a003b953ce29c40` | LoomLang at the base |
| `examples/04-tuple-sum/README.md` | `bace3a65d20fe714cbb2f3d0e00fb355bb714a084b81867a6d2b2e3055721224` | LoomLang at the base |
| `examples/04-tuple-sum/answers.json` | `2dc9082c1d7e84bc37a8f8af37f65ffc997efbf1e7d3e0bfcaa56f13239e5454` | LoomLang at the base |
| `examples/04-tuple-sum/input-1.json` | `2d2a94ae7325edfc183e2a444bb763114c91f82c2313377692967235e0ac2a2d` | LoomLang at the base |
| `examples/04-tuple-sum/input-2.json` | `e70c09c820063357da98010ff79615802c2ca370e10b0acc9f1a8ecb39247f3c` | LoomLang at the base |
| `examples/04-tuple-sum/program.json` | `c31ac5645db392dd7be2f531c84053a834ddcb2397c4715e025f53ae9f4cf838` | LoomLang at the base |
| `examples/05-first-rule/README.md` | `835ffb45e4ead993d4255eb6b77b01deb548421662c55984b14a9662c2994f0c` | LoomLang at the base |
| `examples/05-first-rule/answers.json` | `974c31f42e400d8a9fa11c9cbf6ca577a168af10f3b8b3c3912966f9b1cf7cf9` | LoomLang at the base |
| `examples/05-first-rule/input-1.json` | `48f592deb5494e2101c8273a592ffedba8907c1ffb5e4df7df79e56675295ee5` | LoomLang at the base |
| `examples/05-first-rule/input-2.json` | `eed9aef4f8c405189fd9028a98c3ab27d6fb966ef21421f59db2ce9da009bb85` | LoomLang at the base |
| `examples/05-first-rule/program.json` | `387cfb8d9a0658ee680c6af0d3b988029bd3fbb3216d58a33009cc42d1173536` | LoomLang at the base |
| `examples/06-check-a-double/README.md` | `1999ee3a697331179921a204404c9cee43cb7b2963721abe3cb016b94f92a055` | LoomLang at the base |
| `examples/06-check-a-double/answers.json` | `8deec97e0de1f6c806f81f32151f1a8b721fe4fea00f0f1d7d4c8358aa14a712` | LoomLang at the base |
| `examples/06-check-a-double/input-1.json` | `2e56a09aaa983e7dfd2e88bfa9308cceb60cc96eacd9519280e400f1338bf13d` | LoomLang at the base |
| `examples/06-check-a-double/input-2.json` | `52156ec2e2f836c4385dfb66c35c207c3bafc14a6866ea72771533318ccec52d` | LoomLang at the base |
| `examples/06-check-a-double/program.json` | `65bd9a8baf2218556d93c015e39999276471d29bf61a367f11eee94e5b665468` | LoomLang at the base |
| `examples/07-exact-difference/README.md` | `252d96a156515dbb78f648aec1caee143c5dd4901878746172932e55995d141f` | LoomLang at the base |
| `examples/07-exact-difference/answers.json` | `0b57b84f2687b07372c02cc1a8e991f4634f504fbc7f34fc68a94747c1b15d65` | LoomLang at the base |
| `examples/07-exact-difference/input-1.json` | `74b93bb65c0ac6de5d46fcd2d5d7cb882e448265eefea1b6495db60322f69e4b` | LoomLang at the base |
| `examples/07-exact-difference/input-2.json` | `81a173a80c2f3770018493fe1208b53223da67d4b578db212ae2b8a2764dbf2c` | LoomLang at the base |
| `examples/07-exact-difference/program.json` | `ace28d4c6c9148d6f5ae1d5b65c089f28cfacb8ae2a40f1b142836c7a13eced9` | LoomLang at the base |
| `examples/08-prime-proof-tree/README.md` | `8b51231b4f5ec40dc8c77dd4788bafc9025d71f775483b285a0220fa879df8ab` | LoomLang at the base |
| `examples/08-prime-proof-tree/answers.json` | `19a2d68ba4460333cdc38b07361cb8608ba92ba4e4bca9ad59f17d887dd509e4` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-1.json` | `d38891e8a01a7172f7d89279296051be638762f54839792ebc4e967118676102` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-2.json` | `2715e6718fcc55a09de00d7c432217216097f91786bdc70c3223e019b8b614dc` | LoomLang at the base |
| `examples/08-prime-proof-tree/program.json` | `adea129385bf4533a03345c9d562f4dadf60c1c510e0c8c33280a809f1ccfd5c` | LoomLang at the base |
| `examples/09-shortest-walk/README.md` | `5675f3bbf458490e2c55a74099c9018f7122c29a39e645148a8a43145c3e2eb9` | LoomLang at the base |
| `examples/09-shortest-walk/answers.json` | `63e01315c5d404543e50cef4f3f72b5fe48590becede7c8603907e64d632757c` | LoomLang at the base |
| `examples/09-shortest-walk/input-1.json` | `fd93d1f09b70e5999380d834dba96641d0e156158f9dd8e152436378781d8ebb` | LoomLang at the base |
| `examples/09-shortest-walk/input-2.json` | `4f7f1f65af2330e60f667978a3ccb5a48ef416f5636b7552291feb19ad07d206` | LoomLang at the base |
| `examples/09-shortest-walk/program.json` | `1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250` | LoomLang at the base |
| `examples/10-pell-least-solution/README.md` | `ac2a09de3d1bcc3eabe79a1ac73c523616b9896419c9cef2b0f4f07e191d3580` | LoomLang at the base |
| `examples/10-pell-least-solution/answers.json` | `478564b02660000ca99b68934a0e3e93d4c8517f4b9b9aaca1529fc6d7d8c0df` | LoomLang at the base |
| `examples/10-pell-least-solution/input-1.json` | `1043e2f96fb1b131416307fcc51b69e27b3ffc58f9ae90f481787b6f51997031` | LoomLang at the base |
| `examples/10-pell-least-solution/input-2.json` | `170120d9868d740f263a2c48f5dd40ebf5b78e2c8530819f7b7e79c28d944cbf` | LoomLang at the base |
| `examples/10-pell-least-solution/program.json` | `9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963` | LoomLang at the base |
| `examples/11-planar-triangle/README.md` | `373ce578a49efbf67b8a084dfd99d897819c6d0a9a2724d78d92e6a2b01349f7` | LoomLang at the base |
| `examples/11-planar-triangle/answers.json` | `be347a69bd9a3b8eb6def1f59e23f8bf118d06f7b8d1f434a269da71eeec1b4d` | LoomLang at the base |
| `examples/11-planar-triangle/input-1.json` | `9d945226e12233af70aff2a39b2b6781cb2a17e2b8e726926b1896c947a9383f` | LoomLang at the base |
| `examples/11-planar-triangle/input-2.json` | `3dd16cb4aff3898557f832c5ba724c0c5f27d8bd72e4656711e8d5354d722e4c` | LoomLang at the base |
| `examples/11-planar-triangle/program.json` | `468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf` | LoomLang at the base |
| `examples/12-irreducible-polynomial/README.md` | `ec8058558ab8a47d4fa5ccd445d2bc2ca173b3336c41ce8c3dbd440daf40f929` | LoomLang at the base |
| `examples/12-irreducible-polynomial/answers.json` | `b1ea606abddcf6ee1f03565dc37cacb2de998d9509d063071b2d4bf0b6f2fded` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-1.json` | `b460962ee6fbeb55b198f245e4bd1eb44541c6d53f372d79e9cd92d0902ce01c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-2.json` | `c661eeba27daa7d936d8f0f106acac1bfa209b01aaa75004ee65e9028e0b277c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/program.json` | `16086566cfa0ddadef93c8da3528cf67cc61d2853a246b70ed7eff6fe62e62d5` | LoomLang at the base |
| `examples/13-code-distance/README.md` | `61c0c45f10a2c67c06d770af99095b03feb68184557d71a85c485c4e5491a036` | LoomLang at the base |
| `examples/13-code-distance/answers.json` | `ec7517acf29fd9325f9be0c76e3d987c1b4ca9085397f09c4295608443766550` | LoomLang at the base |
| `examples/13-code-distance/input-1.json` | `d9c335b705ca0c1681419ec737da3c4d9e83de881467437df0c5b31ef44f6107` | LoomLang at the base |
| `examples/13-code-distance/input-2.json` | `ab67fd7395ceab443d995369238cb7e0d678799135dbedeca9cd7379f9bf2dba` | LoomLang at the base |
| `examples/13-code-distance/program.json` | `239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6` | LoomLang at the base |
| `examples/README.md` | `062cbda5de55e4c04a9d999cb87563de03bb5d0ec8e7a6c9cc836fb42c84b5f5` | LoomLang at the base |
| `examples/catalogue.json` | `40fe8abf0b80bcde60458f4d042e367717eb3685d198dd5f8883d4e380a5013d` | LoomLang at the base |
| `examples/run.py` | `ffd6acac3e99c64a17fa4b2efb2160b13869ce3457e5d1025cb8b7d1570353ab` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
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
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/OUTPUT_BINDINGS.json` | `6f1108044aa3e4b9ec041e1a478417ad4ff0ee697537b6adab7bb21f43903d36` | the page of the seven; PAGE.patch goes on top; your branch `dot/0430-the-page-of-seven-corrected` at `dcc7fe5c35646cfa5396b5797918d0c1270a3126` |
| `dot-deliveries/2026-12-23-DOT-0472-TWO-LINES-OF-THE-LARGER-EVALUATOR/OUTPUT_BINDINGS.json` | `9b6c53c216d2557ff21ac0320e80473e0a7bb8b856faa4b22d1ee70282d649ab` | the evaluator's repair; your branch `dot/0472-two-lines-of-the-larger-evaluator` at `e32f5a546f1fd88a8df8663c6bdc429cadeea223` |
| `dot-deliveries/2026-12-23-DOT-0480-THE-PRIME-ON-THE-LARGER-EVALUATOR/OUTPUT_BINDINGS.json` | `0ba44b157f083c750a56139585589687cdcc5ab7e1b27b56b80810569f1fcabb` | the prime program on that evaluator; your branch `dot/0480-the-prime-on-the-larger-evaluator` at `783e8502d7fa1c957b1b8c64335fd7117a9bc2d7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Five programs in the style of examples/, each a run that ends with yes only if a mathematical statement is true and that a mathematician would like to have: the greatest common divisor with its two factors as a certificate; a system of remainders and its solution; a sum of four squares; a solution of x² - d·y² = 1 with its proof that it is the smallest (from the continued fraction); and one of your own choice.
2. For each: the statement, why yes means true, the program, one small and one large start, a wrong certificate that is refused.
3. Check each answer with a small program of your own in Python that shares nothing with it.
4. Where did the language get in your way? Each place with the line of the program, what you wanted to write, and what it cost in work and construction. Negative numbers in the first program are a good test: they come only in a later edition.
5. The prices: what share of the work goes to division, to times, to calls and tuples? Is there an operation that one avoids although it says what one means, because of its price?
6. The order of a division's names (quotient, remainder, tuple) and the answer (0, n) for n divided by 0: did either help or hurt in these programs?
7. At most 20 lines: what would you change on the page before it is sealed, and what can wait?

**Give.** Branch `dot/0488-five-programs-that-need-the-seven` from the base, holding only `dot-deliveries/2026-12-23-DOT-0488-FIVE-PROGRAMS-THAT-NEED-THE-SEVEN/`: REPORT.md with the verdict and its limits first, the five programs, the places where the language got in the way, the 20 lines, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It is given one program without its explanation and says what a yes proves.
