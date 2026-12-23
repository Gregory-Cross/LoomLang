From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:11-06:00

# Dot card 0338 · Loom · Linear systems: the first example, made ready for readers

**Why.** Your checker passed its review: no wrong certificate got through. The page did not: line 103 says that the record contains the input, and it holds only a label; the first example, 1x = 1, gives a mathematician no reason to read on; and a reader can't try a system of their own.

Also inputs, public branch `claude/cloud-2026-12-23-review-of-examples-and-theorem` at commit `7ebbc4a87587373c6d5075b677f34dddff6c7276`:
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/REPORT.md` SHA-256 `26bdc26c850c2b69793479f0b0e51238f39c28afdf3233eb6b791976f77479fd`
- `cloud-deliveries/2026-12-23-review-of-examples-and-theorem/1-linear-systems/REVIEW.md` SHA-256 `f6ead73c2db7032a4c86cbe2a97c4edc0c082e6968d310b0d8c23b1228b15682`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE/OUTPUT_BINDINGS.json` | `1f202b4a9680e63e9b790c3728b8a1fdd4b75673d2170255277cfc95ae433f12` | your checker, proof and page; your branch `dot/0317-linear-systems-as-first-public-example` at `df64f5bc28ae9bde4d3bb1dbfc38f39e9511d7e1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Begin with a system that has no solution, for example x+2y+3z = 1, 4x+5y+6z = 1, 7x+8y+9z = 2 with the multipliers (1, -2, 1), and with a wrong certificate for the same true claim: what does a refusal mean?
2. A small tool that writes a start from A, b and a certificate, and says in plain words when the input isn't one. At most 80 lines, no package needed. It may also look for the certificate; the page then says that the search isn't trusted and the check is.
3. The reader must be able to do it all: every command on the page run from an empty folder on a clean machine, or in the browser playground of the repository. Which way is shorter for a newcomer? Take that one first.
4. What the record shows and what it doesn't: start and record belong together. Show it with 0x = 6 and 0x = 7.
5. The proof linked and readable on its own, with the missing reason in line 12.
6. At most 120 lines. Give it to a private reader who has seen nothing else; change what they misunderstood and say what changed.

**Give.** Branch `dot/0338-linear-systems-the-page-for-the-public` from the base, holding only `dot-deliveries/2026-12-23-DOT-0338-LINEAR-SYSTEMS-THE-PAGE-FOR-THE-PUBLIC/`: REPORT.md with the verdict and its limits first, the page, the tool, the proof, the log of all commands, the reader's questions, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows the page word by word on another machine with a system of its own.
