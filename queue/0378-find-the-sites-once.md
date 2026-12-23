From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:02:57-06:00

# Dot card 0378 · Loom · Find each place of a program once, before the run

**Why.** The evaluator looks up places of a program by going through lists again and again. For long programs its time grows with the square of the length: 4,000 lets in a row take more than four seconds. A reader of the source believes that this can go without changing one byte of any record.

Also inputs, from the branch `claude/cloud-2026-12-23-live-memory-both-rules` at commit `db0e6a830c293726d868bed0c76145c72722916e`:
- `cloud-deliveries/2026-12-23-live-memory-both-rules/OWNER.md`, SHA-256 `760c83420a4efdb0827e3eda3e512b0a280dda40346e37dc20b99143a0832d27`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/REPORT.md`, SHA-256 `072db8f5a01564e7cc9ef6860843dae5a84970a5c51959bbd58b663ed43e5439`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/RUNTIME.md`, SHA-256 `16114e97ff447fe5804d3d94e74f572c29037c653060b915f9c6e64f14b048b3`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/VERDICTS.md`, SHA-256 `74215d4717676f33cf9af1b31320567719702eda5a5f756d676e3c902485dc20`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/1-evaluator-scope.patch`, SHA-256 `774695633efd6fc51dab87165b118399d02931f7245979625beac1caca8d01fe`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/2-pins-scope.patch`, SHA-256 `19069cbfd4545eda9c04a08d0ffcb7fccd7b2389d7f40ae8ee10733486ca2e80`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/3-evaluator-last-read.patch`, SHA-256 `4421b1b4fd430b3494c0adcad5977db828eaaae3b1df48dbff53d78f1b18dec1`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/4-pins-last-read.patch`, SHA-256 `cfd81cd0d8af42a1754dff99dc716e169e88932bf63f87e7f50a6700b0335234`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/text-last-read.patch`, SHA-256 `e0df1104dce821dd94f648e7106542a61a9269fd2559f98ab46d316be64f2114`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/text/EDITION.md`, SHA-256 `02ab83f9ddbe187f006c9de6022ce497d435fe66b11e247b9aeda9064f2e6397`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/text/PROOFS.md`, SHA-256 `118851e6c9b5bdf6c6915312af689d05e0499d7b1018a30214aa27e7eb0edf2a`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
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

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Where does the time go? Measure families of programs of growing length: lets in a row, nested tuples, many definitions, many rules, many branches, a long record. For each the growth, and the place in the source that causes it. Separate the time before the run, in the run and for writing the record.
2. For each cause the smallest change that removes it. The evaluator is the reference: it must stay easy to read, and nothing may depend on the order of a table.
3. Why does no record change? An argument for each change, then all suites of the project with their digests, and 3,000 drawn programs before and after, byte for byte, refused documents and planned stops among them.
4. What happens with two equal names, an unknown name, and a place that is used twice? The message and its order must stay the same.
5. The families again, after the change. What grows with the square still, and why?
6. Patches in order of worth, each on its own, so that one can be taken without the others. Leave the reading and packing of long numbers alone; somebody else decides about that.

**Give.** Branch `dot/0378-find-the-sites-once` from the base, holding only `dot-deliveries/2026-12-23-DOT-0378-FIND-THE-SITES-ONCE/`: REPORT.md with the verdict and its limits first, the measurements, the patches, the arguments, the comparisons, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes the first patch alone, runs the suites and looks for a program whose record or message changes.
