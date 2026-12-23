From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:03:37-06:00

# Dot card 0314 · Loom · Faults in the compiled programs' runtime that our tests miss

**Why.** Your card 0304 showed for the evaluator which faults our tests don't see. The runtime in C is the other half: it has its own numbers, its own memory and its own writer of records.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

All files under `compiler/` and `reference/ocaml/` at the base are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `compiler/CONFORMANCE.md` | `76b4a05d99d64066360ade93c64741eb2be7d405d103d33d6c171ddddc0e1bce` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0304-FAULTS-THAT-OUR-TESTS-MISS/OUTPUT_BINDINGS.json` | `691723203d9d295d7fbbac1de932e1f0248b890aafc588b775efa535d8274f15` | your faults in the evaluator; your branch `dot/0304-faults-that-our-tests-miss` at `dc8b2a647f93c895699a21bd10d88d8047c2d4e3` |
| `dot-deliveries/2026-12-22-DOT-0305-COMPILER-AGAINST-EVALUATOR-AT-RANDOM/OUTPUT_BINDINGS.json` | `8531a486a0f370f116a6860e8eab87aec52f0149a11d838daab62d831fa59fb8` | your comparison at random; your branch `dot/0305-compiler-against-evaluator-at-random` at `0753b4151fd06c497b1781f40e37aeb4cabde521` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Freeze a list of at least 150 single faults in the runtime's C text and in the text that the compiler prints for a program: prices, balances, order of events, holds, stops, names, digits at the edges of a machine word, ownership of a value, endings. Each with file, line and what it breaks.
2. Build each in a scratch copy and run: the edition's own start files, then your 52 documents of 0304, then the drawn programs of 0305. Which is the first to notice it, and by which line of the record?
3. For each fault that nothing notices: a start that does, or the proof that no record can show it. Those that touch only memory (a value let go too late) need another witness; say which one would see it.
4. The smallest set of starts that notices everything that can be noticed, without two that see the same. How does it differ from the 52 for the evaluator?
5. How long does the set take for a compiled program?

**Give.** Branch `dot/0314-runtime-faults-that-our-tests-miss` from the base, holding only `dot-deliveries/2026-12-22-DOT-0314-RUNTIME-FAULTS-THAT-OUR-TESTS-MISS/`: REPORT.md with the verdict and its limits first, the list of faults, the table of who notices what, the set of starts with expected results, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants 15 faults of its own and looks whether your set notices them.
