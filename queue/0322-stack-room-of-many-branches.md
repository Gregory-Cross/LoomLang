From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:48:41-06:00

# Dot card 0322 · Loom · Measure: how much stack a choice with many branches needs

**Why.** The base has a new way to lay out branches: all branches of a choice share one place. Its author measured 272 bytes for a definition with 1,000 small branches, where the older compiler needed 72,224. Nobody else has measured it, and no program with 1,000 branches has been run.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

The commit before the change is `e674e4593585ad6bb6077faea7a2de9600e10587`. All files under `compiler/` at both commits are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Freeze first what you expect, from the text of the compiler: what a definition holds at the same time, and what that gives in bytes for each family of step 2.
2. Families: 2 to 1,000 branches; choices inside choices, depth 1 to the limit; branches of very different size; calls inside branches; many values held at once. For each: the stack use that gcc reports, before and after the change, and whether the compiler takes or refuses the program.
3. Run the programs, also the one with 1,000 branches, taking the first, a middle and the last branch. Same records as the evaluator?
4. Where is the new limit for a real program, and what does the compiler say when it refuses? Is the message clear for a reader who doesn't know the runtime?
5. Does the compiler's own estimate ever lie below what gcc uses? One such case would be the most important result.
6. Your numbers are from Linux and its gcc. Which of them carry over to another gcc, and which don't?

**Give.** Branch `dot/0322-stack-room-of-many-branches` from the base, holding only `dot-deliveries/2026-12-22-DOT-0322-STACK-ROOM-OF-MANY-BRANCHES/`: REPORT.md with the verdict and its limits first, the predictions, the table before and after, the programs, the refusals, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It measures three families on another compiler version.
