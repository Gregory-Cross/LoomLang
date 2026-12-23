From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:03:14-06:00

# Dot card 0345 · Loom · The reference evaluator on Linux in ten minutes

**Why.** Your readers all stopped at the same point: nothing on the two README pages lets a visitor run a program. The pinned build is for Windows with OCaml 5.5.2. You have built the same sources on Linux many times, so the way exists; it isn't written down.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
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
| `dot-deliveries/2026-12-23-DOT-0343-A-NEWCOMER-WALKS-IN/OUTPUT_BINDINGS.json` | `720ee2573856597c149b15de457848bcae69c75bae91baf42a0510b16ae9aca0` | your walks: all three readers stopped at the same place; your branch `dot/0343-a-newcomer-walks-in` at `731fbe8e26acbf997939d2e2d7327d839c6a3b4b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. One script of at most 60 lines, with nothing but OCaml 4.14 or later, Zarith, gcc and Python 3 from a usual distribution: it builds the evaluator from a clone in a folder of its own and changes no file of the repository. It says plainly that this is not the pinned build.
2. Then one command that runs one start of the repository and shows the answer in words, and one that runs all suites of `run.py` against their expected records.
3. Try it on at least two distributions or OCaml versions, from an empty container, with the time that each step takes. What fails, with which message, and what does the script say then?
4. A page of at most 40 lines for `reference/ocaml/`, and the three sentences for README.md that lead to it.
5. The walk of your programmer again, by a private reader who hasn't seen the first: where do they stop now?

**Give.** Branch `dot/0345-running-it-on-linux-in-ten-minutes` from the base, holding only `dot-deliveries/2026-12-23-DOT-0345-RUNNING-IT-ON-LINUX-IN-TEN-MINUTES/`: REPORT.md with the verdict and its limits first, the script, the page, the logs, the walk, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs the script in an empty machine of its own.
