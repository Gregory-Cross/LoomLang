From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:03:20-06:00

# Dot card 0347 · Loom · A drawing of a run for the record's readers

**Why.** A record is a list of lines. A reader sees faster what happened if they see the balances fall, the values appear and go, and the place where a refusal came. The drawing must say nothing that isn't in the record.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0337-HOW-TO-READ-A-RECORD/OUTPUT_BINDINGS.json` | `ef8f3ec2b8bca2ea3758d37915fa2b560b01c515fb72b254d8a40e0fd224c8d5` | your page on reading a record; your branch `dot/0337-how-to-read-a-record` at `36dd7238a114bece4b2d05a648b9cff2eac8d15a` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A program of at most 200 lines in Python without packages, or in plain JavaScript in one HTML file: record in, one picture out (SVG). Compare at least three ways of drawing first, with one small and one long run each, and say why you take one.
2. What must be visible at once: work and construction left, each value from its forming on, calls inside calls, rules tried, the end and its reason. What is better left out?
3. The new names (the k-th value formed is value k) and records of both observers. A record that is broken, cut off or of another edition gets a clear sentence instead of a picture.
4. A run of 10,000 events must still give something that a person can read. How?
5. Nothing in the picture may be guessed. For each mark: the member of the record that it comes from.
6. Show the pictures to a private reader without explanation: what do they think happened? Compare it with the truth.

**Give.** Branch `dot/0347-an-event-by-event-drawing` from the base, holding only `dot-deliveries/2026-12-23-DOT-0347-AN-EVENT-BY-EVENT-DRAWING/`: REPORT.md with the verdict and its limits first, the program, ten pictures, the table of marks, the reader's answers, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It draws three records of its own and compares each mark with the lines.
