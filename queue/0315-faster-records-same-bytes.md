From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:03:41-06:00

# Dot card 0315 · Loom · Faster writing of records without changing a byte

**Why.** Your card 0309 showed that writing records takes most of the time, and that one change gained 12 to 14 percent. Repeated fields make up most of the bytes. How fast can the writer become if every byte stays the same?

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

All files under `compiler/` at the base are inputs; list those that you read.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/README.md` | `26e1d4226981e5509574e9bde3c4cd0e2ac8f8268204da30f847bda9b9fffb3c` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0309-WHERE-A-COMPILED-PROGRAM-SPENDS-ITS-TIME/OUTPUT_BINDINGS.json` | `0dcc76f24875ddd954ce39693f1085fa42f3770f66755a97e3543c49f998b062` | your measurements; your branch `dot/0309-where-a-compiled-program-spends-its-time` at `67e67815b6f256ba0f8b2b2222e354f878bc4341` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Take a long run apart: which members of an event line cost how many bytes and how much time, and which of them are equal to the line before?
2. At most five changes, each a patch of its own on the base, each with the reason why no byte can change. Candidates: text of a value that is written again kept ready, fixed parts of a line written in one piece, digits of numbers in blocks, fewer copies between buffers. Memory: a kept text must be counted and freed; say what it adds at most.
3. For each: the time before and after on your four families at the largest size, at least seven runs, with the spread; largest memory before and after.
4. Same bytes: all start files of edition 3 under both observers, and 2,000 drawn programs, with stops, refusals and failures. The address and undefined-behaviour sanitizers of gcc without a message.
5. All together: how much faster, and what is the new largest share? What would only a change of the record itself bring?
6. For the reviewer: where could each patch write a wrong byte or read freed memory? Plant one fault of each kind and see it noticed.

**Give.** Branch `dot/0315-faster-records-same-bytes` from the base, holding only `dot-deliveries/2026-12-22-DOT-0315-FASTER-RECORDS-SAME-BYTES/`: REPORT.md with the verdict and its limits first, the patches in order, the table of times, the comparison of bytes, the page for the reviewer, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It measures two patches on another machine and reads every line of all of them.
