From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:48:49-06:00

# Dot card 0325 · Loom · Two of your record patches on the new base

**Why.** Two patches of your card 0315, clean text in one piece and fixed text with known length, are the small and safe ones. If a review passes them we want to install them. The runtime has changed since your base.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

All files under `compiler/` at the base are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `compiler/m2/OPEN-ITEM.md` | `5de0f4b93bd39b08edfbd1a385a26614df989cb50c3c430227777cc8faa26214` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0315-FASTER-RECORDS-SAME-BYTES/OUTPUT_BINDINGS.json` | `c82f5dec1b7c3e2b19a05c83081cabdb3bc965f7062134e202bc244c0d3f63f2` | your patches; your branch `dot/0315-faster-records-same-bytes` at `f8b4a463ee24da4b4c03cb6516fd1ed98210ec1a` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Both patches on the new base, each apart. The second changes hundreds of calls: can the same gain come from one change in one place, for example a macro that takes the length of a fixed text at compile time? Prefer the version with the fewest changed lines if it is as fast.
2. For each changed place the reason why no byte can change, in a form that a reviewer can check without running anything.
3. Same bytes: the 132 documents of the test set if your card 0320 has them ready, all start files of edition 3 under both observers, 2,000 drawn programs. Refusals and stops included, counted by kind.
4. Time on your five families, at least seven runs, before and after, with -O0 and with the project's own options. Say what a gain below the spread means.
5. Do editions 1 and 2 use the same writer? Then their generated text and records must stay the same too: show it.
6. The balance patch stays out unless it brings more than three percent alone.

**Give.** Branch `dot/0325-faster-records-on-the-new-base` from the base, holding only `dot-deliveries/2026-12-22-DOT-0325-FASTER-RECORDS-ON-THE-NEW-BASE/`: REPORT.md with the verdict and its limits first, the two patches, the page of reasons, the comparison, the times, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads every changed line and measures once more on Windows.
