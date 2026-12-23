From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:45:18-06:00

# Dot card 0428 · Loom · The table and the refusals, finished

**Why.** Two of your results are nearly there. The table refuses 18 documents that the evaluator takes, and the writer still breaks off with a Python error at 506 places of your panel. Both have the same cure: look at each place once.

Also inputs, from the branch `claude/cloud-2026-12-23-wrong-documents-compiled` at commit `2d46eb71bbcf7ea8da1ce3353d6b5ed0feecfbfa`:
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/HARNESSES.md`, SHA-256 `d8328ed4a39133c3d72ca182e955b60f881aa63826e1f7d099928e5b77d0ace7`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/REPORT.md`, SHA-256 `55f958bbf9c20ae549027c21772a99d7310df9c6ddab6bb1fb21fc8a7e505ea6`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/RULES-HELD.md`, SHA-256 `38066c7612d6410b1b492489388caa361ab6ca2b78bb40fe2b9cff195d682a5c`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/RULES-OWN.md`, SHA-256 `a8648755cb10bf2a62d6fcff9bf772f66545da7e035120b1cdc0d985d698c4ef`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/machine/a1_bundle.py` | `e0121ee5d6186ff9fd7804fb3836362ee31b7b4efbcbd3e64003ec77d04ed81b` | LoomLang at the base |
| `compiler/m2/machine/a1_emit.py` | `dba7bf2ccba389b1829a77156665b72436bd9d69051c8d64bd51eec2be3be95f` | LoomLang at the base |
| `compiler/m2/machine/a2_export.py` | `081073a7ae849406f591b6993f0d33bf98d6d12613bd20ce08cf2ee042b1a496` | LoomLang at the base |
| `compiler/m2/machine/a2_subject.py` | `a69d0d0bb69da60bd5e4c5da2adc41c158b68fe5d5c21c1dfcc8984d5000cefc` | LoomLang at the base |
| `compiler/m2/machine/arms.py` | `f25bb6459db0bdeef6306de50e9afb021cefff172ea2b01d853bd3cc8b4f0530` | LoomLang at the base |
| `compiler/m2/machine/call_twins.py` | `6abfc51d23aa83270aa6c217e196526e2d36f6a232ef6b79eaba672a0fa7bbdd` | LoomLang at the base |
| `compiler/m2/machine/calls.py` | `63e5840064f54e440a096bce908dee50d74ced100cd3be114ecc0b9cecdae421` | LoomLang at the base |
| `compiler/m2/machine/check_image.py` | `0b3b5029ee8d45fd86efd028b5fdf2fdb2ce8fb4fad136ca469eefdeb1301824` | LoomLang at the base |
| `compiler/m2/machine/choices.py` | `7ceb7bff9acb47a5169832fc7cc947e71d4e44d122ca09a5b488d926c1cb0f15` | LoomLang at the base |
| `compiler/m2/machine/fixture/census_controls.py` | `cbf79c16f09066ba353e8f544a52aed2a3d898e8d35dfa02598afc1a31c2577c` | LoomLang at the base |
| `compiler/m2/machine/launcher.py` | `c46e03d4e7a5f687a72d9882e69997c9a41b8e274d8f213882e5adc0b7b576f1` | LoomLang at the base |
| `compiler/m2/machine/live_channel.py` | `b36e34f60dc728d4927803fd147f30d2425f2ebe6e52488e6e5958bdd570c693` | LoomLang at the base |
| `compiler/m2/machine/production_profile.py` | `4793813063d5649061938f2e1f325ce6b340571e0d8ef53731aee19785ab77fb` | LoomLang at the base |
| `compiler/m2/machine/reader/production_assembly.py` | `689e2f6be5e3be9efa3a23fb5df40b4663e5c886fc75866d171b303c5028bc5a` | LoomLang at the base |
| `compiler/m2/machine/record_units.py` | `ee01fa1b8436c62b2685b7bdd72bf2c80cecbad8620f606e95e259704f9f9afe` | LoomLang at the base |
| `compiler/m2/machine/resolution_capture.py` | `3ff625f4d5069432e23eb8ebd702ad0870b16ebde4b341ac6db0b4280f040388` | LoomLang at the base |
| `compiler/m2/machine/resolution_capture_test.py` | `5a2d09a07f04b68168e92cd50f3b8496104e42c1333e037802c94ee958c925ba` | LoomLang at the base |
| `compiler/m2/machine/shared.py` | `72f82ee4cbd6870b1723b8d221455918c13bc78022df7506e5579bf1a3d7a27f` | LoomLang at the base |
| `compiler/m2/machine/sized_read.py` | `f72508c6afb98a88e91f0b01af15f8923f1a60f434673db2498b7c4c58b646f5` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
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
| `dot-deliveries/2026-12-23-DOT-0418-REFUSALS-IN-WORDS/OUTPUT_BINDINGS.json` | `60d074663ef2f4be0b40a91fac7ccc3f606ba3b2fc00fdcab6311a697d8313b9` | refusals in words; your branch `dot/0418-refusals-in-words` at `246a301375854e517949996bb41875daebbbf16f` |
| `dot-deliveries/2026-12-23-DOT-0422-ONE-TABLE-OF-A-RIGHT-DOCUMENT/OUTPUT_BINDINGS.json` | `5e225fe7506e4852fb06dcff4dcc1fab0c0398b1912d8daf74c379a341bd995a` | one table of a right document; your branch `dot/0422-one-table-of-a-right-document` at `d6a6857f782f5aafad1c3719fa3634a0f5c4f457` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The 358 differences of the table, sorted by cause. The false refusals first: repair the table. Of the rest, what can the table say after all, and what belongs to no table?
2. The table as a standing test: it may be laxer than the evaluator only at places that it names itself. A document that breaks this is a finding.
3. The writer: all places where it still breaks off, in `prepare` and later in `emit`. One patch that ends them all with words, in the same manner as your first. Is one general catch at the outside, with the place in the document, better than thirty separate checks? Decide with reasons.
4. No verdict changes, no byte of generated C for any right start of the repository.
5. A run of the repository's own tests that build nothing, as far as they work on Linux.

**Give.** Branch `dot/0428-refusals-finished` from the base, holding only `dot-deliveries/2026-12-23-DOT-0428-REFUSALS-FINISHED/`: REPORT.md with the verdict and its limits first, the repaired table, the patch, the comparisons, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the patch and looks for a right document that it would now refuse.
