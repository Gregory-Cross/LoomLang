From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:24:48-06:00

# Dot card 0394 · Loom · How large may everything be?

**Why.** Each limit of a program is either written on a page, or somebody finds it by accident. The reference evaluator has both kinds. Before edition 3 is frozen we want to know them all: a limit that says "I can't" is fine, one that gives a wrong answer or dies without a word is not. Only ordinary large inputs; no attempt to damage memory, and nothing on reading or packing long numbers, which somebody else decides.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `ab2a48840235c68c2751e0c099da7fda45f4dedf`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `reference/ocaml/run.py` | `00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `3f6364fc65f7b330bb372536b5b0fa445bd70d442e74e1ac0706ea379b542430` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `f2afc524f36c2ebae8b1d1959cf1cf73922bfd01adb33e7d43dd305581b6d2f1` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `194631c80a482cdd4b2a64597a8984c98651349bea35963c94623e519a35a051` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `de3bd8068b4affe55722eb8b473d9c21ae1bd22f946f0f6125672338628e1b08` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0388-EVERY-WAY-A-RUN-CAN-END/OUTPUT_BINDINGS.json` | `bb1335ed6e20f753f1a115702db4ff5707461fdaa3bca4f2b51d8dc068ffe85e` | every way a run can end; your branch `dot/0388-every-way-a-run-can-end` at `cc71ad01c3c869516b3ec9b73085552cbbdeedca` |
| `dot-deliveries/2026-12-23-DOT-0378-FIND-THE-SITES-ONCE/OUTPUT_BINDINGS.json` | `f5b0197751bb9dee7a8d1bad878e69f2de7dd64e97f2b1a99996f41619960367` | find each place once; your branch `dot/0378-find-the-sites-once` at `5baabec75498d219126aafbb851a03adb9414f75` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. From the source: every fixed bound, with its place, its reason if one is given, and what happens at it. Then the bounds that nobody wrote down: recursion of the evaluator itself, the machine's memory, the length of the command line.
2. For each kind of thing a family that grows: definitions, places, depth of nesting, parameters, rules, branches, entries of a tuple, waiting calls, length of names, size of the pool, size of the document, length of the run. How far does it go on your machine within a memory of 1 GB and a minute?
3. At each border the last size that works and the first that doesn't: exit code, message, what is written. Is a record cut in the middle recognisable as cut?
4. Compare with the pages: is each limit named, and does the page say what happens?
5. A border that gives a wrong answer, a misleading message or none: the smallest document for each. That is the result that matters most.
6. A table for PROGRAM-INPUT.md, at most 25 lines, and a test for each named bound: one document just inside, one just outside.

**Give.** Branch `dot/0394-the-largest-things-it-can-take` from the base, holding only `dot-deliveries/2026-12-23-DOT-0394-THE-LARGEST-THINGS-IT-CAN-TAKE/`: REPORT.md with the verdict and its limits first, the list with source places, the families, the borders, the table, the tests, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It picks three things and looks for the border on its own.
