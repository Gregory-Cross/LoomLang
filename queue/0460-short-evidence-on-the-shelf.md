From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T12:44:25-06:00

# Dot card 0460 · Loom · Short evidence on the shelf

**Why.** You have shown twice now where the length of a record comes from, and that writing programs differently doesn't cure it: 41 of 42 records grew. Your other proposal, writing only what differs from the line before, made one wide shape 41 times shorter. Is it the cure for real programs?

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `177af20b0aeebd8a27a4d2d39e11bfd81d75e73cb881423043c8684576354da6` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0447-EVIDENCE-THAT-GROWS-WITH-THE-SQUARE/OUTPUT_BINDINGS.json` | `e8d606513a856bbe8f87aa288b24ca6c51d4a75a3d1ed75ff77e706b41ebf2e9` | evidence by differences; your branch `dot/0447-evidence-that-grows-with-the-square` at `624d8b9b827d84f4dcaa7ed0df73097a72b2086f` |
| `dot-deliveries/2026-12-23-DOT-0456-LARGER-THINGS-ON-THE-SHELF/OUTPUT_BINDINGS.json` | `7edf67a0def6f61ad7b5de8ec1d0cff83ce9603b068db7e666ba5ea970358f55` | less standing open doesn't help; your branch `dot/0456-larger-things-on-the-shelf` at `ddf83f082a586bd5325261373eafa5ca30422d9b` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0426-LARGE-RUNS-FINISHED/OUTPUT_BINDINGS.json` | `3f0eb79b6b74852905802512fd2897e482a9c37c213b6e236ee52c1f1a677037` | large runs; your branch `dot/0426-large-runs-finished` at `f4b3b9662ba65cc802af8a0dbd6c5f8b8e3aae94` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The form of 0447 on the shelf's six programs (08 to 13), at the sizes of 0456 and at the largest that you have from 0426: length before and after, and after an ordinary packer such as gzip on each. If the ordinary packer does as well, say so in the first line.
2. Which parts of the short form save, which don't? The simplest form that keeps nine tenths of the gain.
3. Does the largest input below 64 MB move? For the prime program: does 1009 fit?
4. Back again: the old record from the short one, byte for byte, for every run here, while it is read and with memory that you bound.
5. Damage: cut, changed, two lines exchanged, a line of another run. What does a reader notice, and when? 500 cases.
6. Can somebody check one step in the middle without reading everything before it? With which additional line, at which price?
7. Your lean for the owner in ten lines: a second form of the record, a tool beside the record, or nothing.

**Give.** Branch `dot/0460-short-evidence-on-the-shelf` from the base, holding only `dot-deliveries/2026-12-23-DOT-0460-SHORT-EVIDENCE-ON-THE-SHELF/`: REPORT.md with the verdict and its limits first, the comparison, the simplest form, the reader, the lean, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes the reader from your description alone and reads five short records with it.
