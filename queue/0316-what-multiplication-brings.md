From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:03:46-06:00

# Dot card 0316 · Loom · What the coming operations bring to real programs

**Why.** The next edition gets multiplication, division and five bitwise operations. Your libraries multiply and divide by repeated addition. Before the edition is built we want to see what it brings, and whether an operation is missing that real programs would need.

Also inputs, from the branch `claude/cloud-2026-12-22-multiplication-edition-second-text` at commit `38edc4eb81f7f0a9df593f1cbf34b6aef38959d9`:
- `cloud-deliveries/2026-12-22-multiplication-edition-second-text/EDITION.md`, SHA-256 `6eb334a9a96be6f4e8ee5f77c85c295065c5a37e16d32f9e60d408f9675da0e4`
- `cloud-deliveries/2026-12-22-multiplication-edition-second-text/MEMBERS.md`, SHA-256 `dd07405dbe69f9b90264a8e6c1b5131fa42f950eca7ac44847757fa8e6ee1e79`

Also inputs, from the branch `claude/cloud-2026-12-22-last-review-of-multiplication` at commit `5bcbe5051327f5eff66517ff177d5c16bf167dc6`:
- `cloud-deliveries/2026-12-22-last-review-of-multiplication/CORRECTIONS.md`, SHA-256 `cb5f6995b6163064cee057f1c02af64c83a8ba106faf8ec7654bf3442ff31632`
- `cloud-deliveries/2026-12-22-last-review-of-multiplication/evaluator/e4.mjs`, SHA-256 `48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b`

`e4.mjs` is a second evaluator for that edition; it needs only Node. The text gets the 17 corrections of CORRECTIONS.md; none changes a price.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | integers; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |
| `dot-deliveries/2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3/OUTPUT_BINDINGS.json` | `ea20c9dbd444ceea5b3cb8d13559c26f02cbe35912810ef72973d0440e44adf7` | fractions; your branch `dot/0310-fractions-in-edition-3` at `4152aa339e7b883517df1702ce2631219f8de61e` |
| `dot-deliveries/2026-12-22-DOT-0270-LINEAR-SYSTEMS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `fd8bc87fe06517c9c104d45b35753c70f7a709d2779554b70b39fb3dff4c1071` | linear systems; your branch `dot/0270-linear-systems-with-certificates` at `6183fdb24bcb37689c171844d4e8dabbfb40c314` |
| `dot-deliveries/2026-12-22-DOT-0313-POLYNOMIAL-IDENTITIES-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `438bc77644c8a9afa368fe674716dbe571f766e541bbd813b7831034f4b1e44d` | polynomials; your branch `dot/0313-polynomial-identities-with-certificates` at `a7a1544a3acd4916ce084b706a8111048a3ff4fe` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Write the four libraries again with the new operations, as start documents of the new edition. The same results on the same inputs, checked on at least 500 inputs each.
2. Prices before and after, for sizes from one digit up to the largest that the old program could do in your workshop: work, construction, number of events. Where do the curves cross? Is there a case where the old program is cheaper, and why?
3. Which programs become possible that weren't? The largest system, fraction and polynomial within an allowance of ten million work, before and after.
4. The greatest common divisor by division and by shifting: which is cheaper in this edition's prices, for which widths? With proof or a table.
5. What is still slow, or awkward to write? At most three proposals for later editions, each with the program that wants it. The edition itself is decided and stays as it is.
6. Any place in its text that you could read in two ways while writing these programs.

**Give.** Branch `dot/0316-what-multiplication-brings` from the base, holding only `dot-deliveries/2026-12-22-DOT-0316-WHAT-MULTIPLICATION-BRINGS/`: REPORT.md with the verdict and its limits first, the four libraries, the tables of prices, the list of proposals, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It works out five prices by hand from the text.
