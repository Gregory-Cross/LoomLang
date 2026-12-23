From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:43:59-06:00

# Dot card 0413 · Loom · Today's evaluator, and all that waits for it

**Why.** Your last five deliveries are good, but each says NOT RUN at the decisive place, partly because AGENTS.md asks for tools that you don't have, partly because three files of the evaluator changed this morning. One card for all of it.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `177af20b0aeebd8a27a4d2d39e11bfd81d75e73cb881423043c8684576354da6` | LoomLang at the base |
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
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf of programs; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0409-TEACH-A-MODEL-TO-WRITE-LOOM/OUTPUT_BINDINGS.json` | `225daf9a2b070da6c74eb330f5a2507ebbc80bee9dda2ca66e7f5a83ecb1813e` | the sheet for language models; your branch `dot/0409-teach-a-model-to-write-loom` at `f88851dbbc79d6c11a69acacd5f6db196fd53f0d` |
| `dot-deliveries/2026-12-23-DOT-0410-YOUR-EVALUATOR-AND-THE-TEST-SET/OUTPUT_BINDINGS.json` | `ca7956bfa40ef794ec6eba39cca6ffd85767ee6713253a0fa20f4c2ac6faf8af` | your evaluator and the test set; your branch `dot/0410-your-evaluator-and-the-test-set` at `d7c5ca27332b748b2d8f2639b7ba970095499c2b` |
| `dot-deliveries/2026-12-23-DOT-0411-A-SHORT-RECORD/OUTPUT_BINDINGS.json` | `ac8b525010e960a80f9ad5c323c58987cb7a3c16f4383ee09bcb55f9cd97b26f` | a short record; your branch `dot/0411-a-short-record` at `777520687ff25794011498934416ec8ba43542a5` |
| `dot-deliveries/2026-12-23-DOT-0412-ONE-LOOP-FOR-BOTH/OUTPUT_BINDINGS.json` | `ef623bd96f9eb0e0a0671fe424e07a72783eebec033f6afedcfae206595c036b` | one loop for both; your branch `dot/0412-one-loop-for-both` at `6d76ef481a56320364d6ea9bc1131b41a95366a4` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Build the evaluator from the sources bound here, with its own tests as far as they run on Linux. Say how your image differs from ours.
2. The shelf of 0408: all programs, all inputs, the runner for all and for one, in a fresh clone with your patch. New records where the names changed. Then each program with an input that a visitor might type wrongly.
3. The sixty programs of 0409 and all hidden tests on today's evaluator.
4. The three new documents of 0410, and the count of 0410 again on today's image.
5. 0411 and 0412: the comparisons marked NOT RUN, as far as today's evaluator can do them.
6. For each of the five a corrected folder with its new status. What is still not run, and why?
7. What did you have to guess when building? A patch of at most twenty lines for the README of the evaluator that would have saved you the time.

**Give.** Branch `dot/0413-run-what-was-not-run` from the base, holding only `dot-deliveries/2026-12-23-DOT-0413-RUN-WHAT-WAS-NOT-RUN/`: REPORT.md with the verdict and its limits first, the image with its hashes, five corrected folders, the README patch, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows the build page as a stranger as far as reading goes.
