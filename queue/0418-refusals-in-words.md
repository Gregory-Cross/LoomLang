From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T09:04:00-06:00

# Dot card 0418 · Loom · A refusal in words instead of a Python error

**Why.** The compiler refuses every wrong document that we could think of, 14,626 of them. But 2,971 times it does so by breaking off with a KeyError or a TypeError. No wrong program comes out, yet the person who made the mistake learns nothing. The reviewer proposes one check of the outer members in `a1_emit.prepare`, not in `start`, for a reason written in HARNESSES.md.

Also inputs, from the branch `claude/cloud-2026-12-23-wrong-documents-compiled` at commit `2d46eb71bbcf7ea8da1ce3353d6b5ed0feecfbfa`:
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/HARNESSES.md`, SHA-256 `d8328ed4a39133c3d72ca182e955b60f881aa63826e1f7d099928e5b77d0ace7`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/REPORT.md`, SHA-256 `55f958bbf9c20ae549027c21772a99d7310df9c6ddab6bb1fb21fc8a7e505ea6`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/RULES-HELD.md`, SHA-256 `38066c7612d6410b1b492489388caa361ab6ca2b78bb40fe2b9cff195d682a5c`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/patches/E1-rest.patch`, SHA-256 `bdcbaf54e845788654795a5818c672e156e0d7b4d8177d250c92dea6ec4295da`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/patches/F1-arm-in-cell-0.patch`, SHA-256 `08ace00bf5270785cfd0bcdc1c6c13e4564a50c8a12e9e1f7862f7161c34519d`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/patches/F2-largest-case-number.patch`, SHA-256 `6bd7482e9b88d8329c9434447125f3484607944a929f52be82d7fac7cc050526`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/patches/N1-labels-and-limits.patch`, SHA-256 `0dd1f116f16d346de1e1e52cb4083b5127fd79ee706120e3c5227773d178d088`
- `cloud-deliveries/2026-12-23-wrong-documents-compiled/patches/catalogue-additions.patch`, SHA-256 `b91cfc67bff404b462d1a13febe744bbb68d8678535664b56061700743f37f42`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (1 GB unless the card says more), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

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
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0402-A-CATALOGUE-OF-WRONG-DOCUMENTS/OUTPUT_BINDINGS.json` | `0f40f2518133f613765376868a2915a0aeff04b8ff36014964879384ee785f5d` | the catalogue of wrong documents; your branch `dot/0402-a-catalogue-of-wrong-documents` at `99a6b38fd8b59d7f4678466a2fcd1095a7d7d08c` |
| `dot-deliveries/2026-12-23-DOT-0404-SAY-WHAT-IS-WRONG/OUTPUT_BINDINGS.json` | `37366f8efe28b23ef6727aa3d25e528e11467d2eaca21d4e7d9f2dcaab4a9c82` | messages of the evaluator; your branch `dot/0404-say-what-is-wrong` at `dac0809873abd49c67f83e65dc58bbf219f566ca` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Group the ways in which the writer breaks off: which missing or wrong member, which place in the code. How many places are there really?
2. One patch: a refusal that names the member, its place in the document and what was expected, in the manner of the messages that you proposed for the evaluator. No right document is refused, no wrong one accepted that was refused before, and no byte of generated C changes for any right start: show all three on every start of the repository.
3. Many harnesses build their own documents and rely on `start` as it is; HARNESSES.md lists them. Which would notice your patch?
4. Where writer and evaluator refuse the same document, do they give the same reason? List the cases where a person would be sent to two different places.
5. Five readers get ten messages each, without the documents: do they find the mistake? Before and after.
6. Is there one description of a right document from which both checks could be made? A page with your view; no code.

**Give.** Branch `dot/0418-refusals-in-words` from the base, holding only `dot-deliveries/2026-12-23-DOT-0418-REFUSALS-IN-WORDS/`: REPORT.md with the verdict and its limits first, the groups, the patch, the comparisons, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets three messages and says which line it would change.
