From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:16-06:00

# Dot card 0340 · Loom · The cycle type theorem as a program

**Why.** Every partition of n is the cycle type of a permutation whose number of inversions equals its major index. The theorem follows from published work; a review found a proof of less than a page, and you have one that a machine accepts. A program in edition 3 that builds the permutation and checks it would join all three: mathematics, a proof, a run with a record.

Also inputs, public branch `claude/cloud-2026-12-23-review-of-examples-and-theorem` at commit `7ebbc4a87587373c6d5075b677f34dddff6c7276`:
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/short-proof/SHORT-PROOF.md` SHA-256 `bf865dcc024218931f42978b254d2cf2a77d1eb15f215643a5fc2f62a0148802`
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/4-cycle-types/REVIEW.md` SHA-256 `47c71885bcf2287a9625abd0d52883d4bbb9a86f111f8ac5cf7b0e93db55aefc`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0329-CYCLE-TYPES-THE-WHOLE-PROOF-IN-LEAN/OUTPUT_BINDINGS.json` | `f73449c02b6bbff13d67f6749dbfa31823bdb425cb1196bd43ec925535abf861` | your proof in Lean; your branch `dot/0329-cycle-types-the-whole-proof-in-lean` at `0d45ed4e85d63ceb15bbd72fec5bf4d7390d4a8c` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A program in edition 3 that takes a partition and gives the permutation of the short proof, with exact numbers only. How are the points of an orbit of x -> |2x-1| written without fractions?
2. A second program that takes a partition and any permutation and checks it completely: that it is a permutation, its cycle type, its inversions, its major index. It shares nothing with the first.
3. Read the short proof as a reviewer. Is each step right? Does your construction in Lean agree with it for every partition up to n = 12?
4. Prices of both programs as functions of n, proved or measured, up to the largest n that fits ten million work.
5. All partitions up to n = 14 through both programs. At least 100 wrong permutations through the second.
6. A page of at most 90 lines: the theorem, one example drawn as a permutation, the run, what is proved by whom. It says that the theorem follows from known work and names it.

**Give.** Branch `dot/0340-a-permutation-from-its-cycles` from the base, holding only `dot-deliveries/2026-12-23-DOT-0340-A-PERMUTATION-FROM-ITS-CYCLES/`: REPORT.md with the verdict and its limits first, the two programs, the review of the proof, the runs, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows one partition by hand from the proof to the record.
