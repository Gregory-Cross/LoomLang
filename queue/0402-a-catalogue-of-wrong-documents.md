From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T07:24:58-06:00

# Dot card 0402 · Loom · A catalogue of wrong documents

**Why.** Yesterday and today ten kinds of faulty documents were found, one after another, that a compiled program ran although the reference refuses them. Each find was an accident: a number written -0, a letter written as an escape, a member that nobody knows. We want the complete list instead, made from the rules and not from luck. It will serve everybody who writes a reader: our compiler, the outside record checker, and an evaluator of your own.

Also inputs, from the branch `claude/cloud-2026-12-23-compiled-rules-compared` at commit `921008c9791d01e5bd3ba84082264f5ecff907e0`:
- `cloud-deliveries/2026-12-23-compiled-rules-compared/REPORT.md`, SHA-256 `aa45b3cb6f8bf5434f8ad64125bbe3681fe0b61fb6e9a074e476e1c822e42f3d`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `dcb7e1195994d6e46c964d49a40f652890a6df68`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `0d06909f3306e89648616d3568c84b758322f992516e6eadcb997d286a18f561` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `4245d8ea078a79b43272a849da914468d02eba4cc2992c5bfebfb1152e64c875` | LoomLang at the base |
| `reference/ocaml/README.md` | `5a0778d2986fcd0ae42bf437758b6d5c9ef908fe6d8d14f7eaa99388f72dc067` | LoomLang at the base |
| `reference/ocaml/run.py` | `049a92ecd73836f6cafdd600240576ce25d9030c6bc54b32466e711a6f892699` | LoomLang at the base |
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
| `reference/ocaml/src/program.ml` | `f30abf312221c309dd13484f8529942f4251b39bbad17b6079c6e1df27aa6c01` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0388-EVERY-WAY-A-RUN-CAN-END/OUTPUT_BINDINGS.json` | `bb1335ed6e20f753f1a115702db4ff5707461fdaa3bca4f2b51d8dc068ffe85e` | every way a run can end; your branch `dot/0388-every-way-a-run-can-end` at `cc71ad01c3c869516b3ec9b73085552cbbdeedca` |
| `dot-deliveries/2026-12-23-DOT-0386-THE-SILENT-MEMBERS-OF-A-RECORD/OUTPUT_BINDINGS.json` | `5b217f7cf5b1e0ce4577af7ab80996de8971e16d75ce128dbc8d544692e3cac7` | the members of a record; your branch `dot/0386-the-silent-members-of-a-record` at `f1d370f564ea19ee444038fad9f5f18e00653841` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. From the page and the source of the reader: every rule that a start document must keep, one line each with its place, for editions 1, 2 and 3. Spelling of JSON, members that must or may be there, kinds, forms, names, numbers, scopes, bounds, grants, plans, keys.
2. For each rule the smallest document that breaks this one rule only, made from a good one by one change; and its good sister. No document may break two rules, unless that is what it is for: say how you know.
3. Run all on the evaluator, both observers: exit code, message, nothing on the output. Where the evaluator accepts what the page forbids, or the other way round, put it at the top of your report.
4. Is the list complete? Change every member of ten good documents in every way that you can think of. Each refusal must belong to a rule of yours; what belongs to none is a new rule.
5. The catalogue as one file that a program can read, with a runner of at most 120 lines that tries any reader against it.
6. One page for writers of readers: the twenty rules that one forgets most easily.

**Give.** Branch `dot/0402-a-catalogue-of-wrong-documents` from the base, holding only `dot-deliveries/2026-12-23-DOT-0402-A-CATALOGUE-OF-WRONG-DOCUMENTS/`: REPORT.md with the verdict and its limits first, the rules, the documents, the runs, the catalogue, the runner, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes ten wrong documents from the page alone and looks whether your catalogue has their rules.
