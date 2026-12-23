From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T00:45:22-06:00

# Dot card 0331 · Loom · Price bounds: two checkers that don't share their rules

**Why.** A review passed your bounds with corrections: the caps don't cap, the word PASS must say what it assumes, and the checker shares all its rules with the program that proposes the bound. The reviewer wrote a second checker of 91 lines. Two checkers with nothing in common are what we want to keep.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-faults-and-bounds` at commit `fabf55fad0fbd30ed6b173d00ab2d29dfbfabf69`:
- `cloud-deliveries/2026-12-22-review-of-faults-and-bounds/REPORT.md`, SHA-256 `bb246e5fe2a615055ff08ebf3c66aa3d89bd5640cb09700267b5c59798566f2a`
- `cloud-deliveries/2026-12-22-review-of-faults-and-bounds/0312/REVIEW.md`, SHA-256 `a8eab7c0c7787882393b07da58219b3074ede7fdedd5561c58f44613b411ec62`
- `cloud-deliveries/2026-12-22-review-of-faults-and-bounds/0312/checks/own.py`, SHA-256 `d416bef293011c9dfb56f2a6573d3e383e8064dcf9bb105564e6b7023ebf3cdb`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0312-PRICE-BOUNDS-READ-FROM-THE-TEXT/OUTPUT_BINDINGS.json` | `d10f249b24384c34342ce901fe9966a3c9d76cfe22f7d87a3b49af430be880ef` | your bounds; your branch `dot/0312-price-bounds-read-from-the-text` at `f0bc65a2fb09acb9a92766ab4bcc01bba74addad` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Your corrections, each with the case that showed the fault.
2. Read the second checker as a reviewer: each rule against the page. Does it accept a bound that is too small?
3. Both checkers on 10,000 programs of at least six shapes: which accepts what the other refuses, and which of them is right? The real run decides.
4. How far above the real price do the bounds lie, by shape? Where are they useless, and what one rule would help most?
5. What must a reader trust in the end: name each rule, its sentence in the edition and its proof.
6. PROPOSED: the format of a bound that travels with a program, so that a stranger can check it without running it.

**Give.** Branch `dot/0331-price-bounds-with-two-kernels` from the base, holding only `dot-deliveries/2026-12-23-DOT-0331-PRICE-BOUNDS-WITH-TWO-KERNELS/`: REPORT.md with the verdict and its limits first, the corrected program, the review of the second checker, the table of disagreements, the format, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes three wrong bounds and looks whether both checkers refuse them.
