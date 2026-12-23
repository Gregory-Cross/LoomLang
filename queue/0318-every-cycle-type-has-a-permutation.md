From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:03:59-06:00

# Dot card 0318 · Loom · Every cycle type has a permutation with inv = maj: a second proof

**Why.** Your card 0298 left a question open: is every partition of n the cycle type of a permutation whose number of inversions equals its major index? A review settled it with a proof that has a finite part checked by computer. Nobody outside that review has read it, and we don't know whether it is known.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-mathematics-and-c` at commit `fbb16799b82652f522db95f16a1ba77ff8ea1e00`:
- `cloud-deliveries/2026-12-22-review-of-mathematics-and-c/0298/REVIEW.md`, SHA-256 `b83731317f0d2881f25810275636204f225b7627ff27a07328205d2dd8ae12db`
- `cloud-deliveries/2026-12-22-review-of-mathematics-and-c/0298/EXPECTED.md`, SHA-256 `9297aaac8cc0adb1ba0fbf96970e6a06e60eb4ebd6c53b2b9145b3378eb8c6c4`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `dot-deliveries/2026-12-22-DOT-0298-PERMUTATIONS-BY-TYPE/OUTPUT_BINDINGS.json` | `53c9aca3bb3ca71055522e843d7a6c77d7f99e721f0dfd4c3276edff8bcadd55` | your tables and your conjecture; your branch `dot/0298-permutations-by-type` at `14b6b4e6eb6d78502e2bdad91eb8c0486aaa5455` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read the proof as a referee who wants to refute it: each definition, each step, what the finite part must show and whether it does. Write your own program for the finite part, by another method, and freeze what it must find before you run it.
2. A test from outside: for every partition of n up to 12 or as far as you get, construct the permutation that the proof promises and check it directly.
3. Is there a proof without a computer, or with a finite part that fits on a page? Try for a fixed time; say what you tried and where it failed.
4. The literature: inversions, major index, cycle type; Foata, Schützenberger, Gessel, Reutenauer and those who cite them. Search by generic mathematical terms. Is the statement known, or does it follow from something known? What you could not open, you say; never call it new, only "not found".
5. A clean text of at most four pages: statement, proof, the finite part as a table that a reader can check, and what rests on a computer.
6. PROPOSED: the finite part as a Loom program that checks its own table. Only the plan and an estimate of its price.

**Give.** Branch `dot/0318-every-cycle-type-has-a-permutation` from the base, holding only `dot-deliveries/2026-12-22-DOT-0318-EVERY-CYCLE-TYPE-HAS-A-PERMUTATION/`: REPORT.md with the verdict and its limits first, the referee's report, your program, the table of permutations, the text, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks the finite part by hand on three cases and reads the text without the first proof.
