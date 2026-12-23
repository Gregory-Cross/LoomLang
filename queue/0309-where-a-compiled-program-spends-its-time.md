From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T22:20:46-06:00

# Dot card 0309 · Loom · Where a compiled program of edition 3 spends its time

**Why.** Compiled programs of edition 3 now also run on Linux. Nobody has measured where their time goes. One event writes a record of several thousand bytes; is the time in writing records, in numbers, in the search for equal values, or elsewhere? We want to know before we improve anything.

The files that build and run them on Linux, at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/ref.py`, SHA-256 `1590ca293086ceaa034097aa4458226ae10910d2b6058169901de7ba0ea028a9`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/timing_0291.py`, SHA-256 `158b075f02da5b0480ef587a79057dda44b7469d36f7fef1c37462bb3d61799b`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/timing_0291.out`, SHA-256 `084ceaa81943ae304f44d6e6e38f05029bc7d1c0fba0b86b550f09f010124329`

For this card all files under `compiler/` and `reference/ocaml/` at the base are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `compiler/CONFORMANCE.md` | `76b4a05d99d64066360ade93c64741eb2be7d405d103d33d6c171ddddc0e1bce` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0306-EIGHTEEN-POINTS-SECOND-TEXT/OUTPUT_BINDINGS.json` | `9cd511d0497c177654342b6c72cf5c4e4b6b07fc4edc7909aa92d1d8b4f73372` | a long run of 128,637 paid events; your branch `dot/0306-eighteen-points-second-text` at `ee947f7e4003f75dd1dcbefe7702512c2a5ca3f5` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Build the reference evaluator and compiled programs as in those files. First control: ten programs give the evaluator's records byte for byte.
2. Five families with one size each that you can double: long chains of small events, wide numbers, many formed values that stay alive, many equal values, deep calls. The program of 0306 too, if the compiler takes it; it takes no program with rules yet.
3. For each family at four sizes or more: seconds, bytes written, largest memory, and time per paid event. Does it grow in proportion to the events, or faster? Each time at least five runs, with the spread.
4. A profile of the largest size: the share of each C function, once with the records written to a file and once with them thrown away. Say what the profiler itself costs.
5. Name each place that grows faster than its price would let one expect, with file and line and the smallest program that shows it.
6. PROPOSED: the three changes that would gain the most without changing one byte of a record, each with an estimate. Try the first in a scratch copy and measure it: same records, how much faster?

**Give.** Branch `dot/0309-where-a-compiled-program-spends-its-time` from the base, holding only `dot-deliveries/2026-12-22-DOT-0309-WHERE-A-COMPILED-PROGRAM-SPENDS-ITS-TIME/`: REPORT.md with the verdict and its limits first, the table of measurements with the raw numbers, the profiles, the list of places, the trial change as a patch, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It repeats two families on another machine; only the shape of the growth has to agree, not the seconds.
