From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:24:51-06:00

# Dot card 0456 · Loom · Larger things on the shelf

**Why.** A stranger who tries the shelf's prime program with 1009 gets no answer: the record has passed 64 MB. The price isn't the reason, and neither is the arithmetic. You found the cause: whatever stands open around a step is written again at each step. A program with less standing open writes less, for the same answer.

Also inputs, from the branch `claude/cloud-2026-12-23-visitors-last-reader` at commit `f96a0248791651750c5aa1fec368873ad73ff65c`:
- `cloud-deliveries/2026-12-23-visitors-last-reader/CORRECTIONS.patch`, SHA-256 `f9c3b63e000f58d16a4a07e347b19422ffc9e784ec4be880b9c985e6f0ee95ef`
- `cloud-deliveries/2026-12-23-visitors-last-reader/JOINED.patch`, SHA-256 `e4922c540e6a1ad1279509527628594823f90e28f256e1575096a0f95ce0c298`
- `cloud-deliveries/2026-12-23-visitors-last-reader/OWNER.md`, SHA-256 `b21dc45b7053a403ed6551dc93cf185bc0a931ca165183a9c492471bdaaa68d3`
- `cloud-deliveries/2026-12-23-visitors-last-reader/REPORT.md`, SHA-256 `f2d1090ab3e530a34ae8f60d0210e70d563b10613c29c67436f0cdbacf185fe1`
- `cloud-deliveries/2026-12-23-visitors-last-reader/build414/BUILD-4.14.patch`, SHA-256 `1b94baa26432bf188c26624f97259a9cf46d8dcd752374da1617aeeb19bae6f8`
- `cloud-deliveries/2026-12-23-visitors-last-reader/viewer/VIEWER.md`, SHA-256 `8d03977a96962d70a7e3a4def3d022f162a1f8acf46a2f057f015136426e470c`
- `cloud-deliveries/2026-12-23-visitors-last-reader/viewer/VIEWER.patch`, SHA-256 `3b318a298420d695e4bff179ac5c1a0e0f88c7bb2abdb6c9523a9bbf1a1d64d4`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `177af20b0aeebd8a27a4d2d39e11bfd81d75e73cb881423043c8684576354da6` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0445-PRICE-AND-TIME-FINISHED/OUTPUT_BINDINGS.json` | `e423c54f021884316ac3672233dc73ec99085a0641f555f65e52ac17ecc11c38` | price and time; your branch `dot/0445-price-and-time-finished` at `9026ad34d774862b5ff6f3a414573e61d6f06e7a` |
| `dot-deliveries/2026-12-23-DOT-0426-LARGE-RUNS-FINISHED/OUTPUT_BINDINGS.json` | `3f0eb79b6b74852905802512fd2897e482a9c37c213b6e236ee52c1f1a677037` | large runs; your branch `dot/0426-large-runs-finished` at `f4b3b9662ba65cc802af8a0dbd6c5f8b8e3aae94` |
| `dot-deliveries/2026-12-23-DOT-0427-STRUCTURES-WITH-PRICES/OUTPUT_BINDINGS.json` | `3249849bc1f5f91d37913cc52b629b8b3e171de85d0e064361e7490c76f83a55` | structures; your branch `dot/0427-structures-with-prices` at `7f1836abab1acb8c9c5c20464540a6fb16bcfbd2` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. For each of the six certificate programs (08 to 13): how long is the record, by input size, and which open parts are repeated? A formula, checked on five sizes.
2. Write each again so that little stands open: calls in last place, small tuples handed on, long parts put away as names early. Same claim, same meaning of an accepted certificate, readable by a stranger.
3. Old and new side by side: largest input that ends below 64 MB, price, lines of program.
4. Is there an input that one accepts and the other refuses? 2,000 drawn ones, right and wrong certificates.
5. Three rules for writers that follow from this, each with its smallest example: for the page on writing programs.
6. Do the rules make programs worse to read? Say honestly where you would not follow them.

**Give.** Branch `dot/0456-larger-things-on-the-shelf` from the base, holding only `dot-deliveries/2026-12-23-DOT-0456-LARGER-THINGS-ON-THE-SHELF/`: REPORT.md with the verdict and its limits first, the formulas, the programs, the comparison, the three rules, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It rewrites one program by your three rules, without seeing yours.
