From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:04:02-06:00

# Dot card 0319 · Loom · Prime numbers with certificates

**Why.** That a number is prime can be shown by a short certificate (Pratt, 1975), which a small program checks. It is an example that everybody understands, and it shows what the coming multiplication is good for.

Also inputs, from the branch `claude/cloud-2026-12-22-multiplication-edition-second-text` at commit `38edc4eb81f7f0a9df593f1cbf34b6aef38959d9`:
- `cloud-deliveries/2026-12-22-multiplication-edition-second-text/EDITION.md`, SHA-256 `6eb334a9a96be6f4e8ee5f77c85c295065c5a37e16d32f9e60d408f9675da0e4`

Also inputs, from the branch `claude/cloud-2026-12-22-last-review-of-multiplication` at commit `5bcbe5051327f5eff66517ff177d5c16bf167dc6`:
- `cloud-deliveries/2026-12-22-last-review-of-multiplication/CORRECTIONS.md`, SHA-256 `cb5f6995b6163064cee057f1c02af64c83a8ba106faf8ec7654bf3442ff31632`
- `cloud-deliveries/2026-12-22-last-review-of-multiplication/evaluator/e4.mjs`, SHA-256 `48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS/OUTPUT_BINDINGS.json` | `557fd8898c2330f791b6e827213e91f66e237746919d69b67d27a55ec51afb23` | your integers and their division; your branch `dot/0303-integers-as-two-rows` at `9b032cf36734402b0066fe6e42cef836c56a6253` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The certificate as a value of edition 3 and a checker that checks the whole of it: the shape, the product of the prime factors, each power, the certificates inside. Prove what the answer "prime" establishes, with no gap for a wrong certificate.
2. A second certificate for "composite": a factor. What does the program answer if neither is given?
3. Powers modulo n in edition 3 without multiplication: choose the cheapest way and prove its price. The same checker in the coming edition, run on `e4.mjs`.
4. Certificates for all primes up to 200, and for the largest prime that each edition can do within ten million work. Predictions first, then runs.
5. At least 200 wrong certificates, one change each: all refused?
6. A page of at most 60 lines for a reader who knows what a prime is and nothing else.

**Give.** Branch `dot/0319-prime-numbers-with-certificates` from the base, holding only `dot-deliveries/2026-12-22-DOT-0319-PRIME-NUMBERS-WITH-CERTIFICATES/`: REPORT.md with the verdict and its limits first, both checkers, the certificates, the table of prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks one certificate by hand and tries to get a composite number accepted.
