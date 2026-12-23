From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:43:04-06:00

# Dot card 0361 · Loom · One library for integers and fractions

**Why.** Your integers and fractions passed a review, but a program can't use both: ten definitions have the same name. Nor do the pages say how to call them. Every later program with exact numbers would start here, so this must be easy to copy and hard to use wrongly.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-seven-results` at commit `7b7cc1860ff874ac074fbcb1fef90e5e7d003688`:
- `cloud-deliveries/2026-12-23-review-of-seven-results/1-cycle-types/REVIEW.md`, SHA-256 `43ce9cf80f42de653a068a608dcf2fb7faa0681d4891c9fc5025252f6919ebe2`
- `cloud-deliveries/2026-12-23-review-of-seven-results/2-matchings-and-roots/0330/0330.patch`, SHA-256 `2dabc96c21fb74031c355a982eb56390d1c8c19af879e1c37d95c4cdc267037c`
- `cloud-deliveries/2026-12-23-review-of-seven-results/2-matchings-and-roots/0330/REVIEW.md`, SHA-256 `fdbd5077db2c1ee3ca755ec75504956d18677f054fe7417af239a8c6f3c46669`
- `cloud-deliveries/2026-12-23-review-of-seven-results/2-matchings-and-roots/0342/0342.patch`, SHA-256 `f46f48a5d9e8dcdc7483a0b050104d4b9d2040e269a2826860e5949d9074d83d`
- `cloud-deliveries/2026-12-23-review-of-seven-results/2-matchings-and-roots/0342/REVIEW.md`, SHA-256 `10fd2fbb121e221db62b044f8d8db0941a7b8bdb91e530334c9c499d9df6c2eb`
- `cloud-deliveries/2026-12-23-review-of-seven-results/3-integers-and-fractions/0332.patch`, SHA-256 `c67372b4fffcbcf096f8f1b3baaff3f0610d7cd6d1c14ae29f38e1a8b98b2a86`
- `cloud-deliveries/2026-12-23-review-of-seven-results/3-integers-and-fractions/REVIEW.md`, SHA-256 `928b54829af4abd7b0645a59799441408f67cebc63d91b2bd631ad2d36ad692f`
- `cloud-deliveries/2026-12-23-review-of-seven-results/4-price-bounds/0331-guard.patch`, SHA-256 `dc52879a0da830132c1f39ad6833473fd9a1fcbbf85617e4091a7543eba3305e`
- `cloud-deliveries/2026-12-23-review-of-seven-results/4-price-bounds/0331.patch`, SHA-256 `8fb7b9009cf5a08ddd42a74fc0536d66bf6dd0e3bebd9596a15d238f68c66af8`
- `cloud-deliveries/2026-12-23-review-of-seven-results/4-price-bounds/REVIEW.md`, SHA-256 `c6c9d93b6ed859ae8d845d60c1c670ffde853e8384432bcba07bcedacedf44be`
- `cloud-deliveries/2026-12-23-review-of-seven-results/5-linear-systems/0338.patch`, SHA-256 `5097e477b149dbfff97a44b1a9486ccf09ec6f61890e5eb7a33c7635816dd0c9`
- `cloud-deliveries/2026-12-23-review-of-seven-results/5-linear-systems/REVIEW.md`, SHA-256 `92a26f21dc1b2c613720165575e6380af561061ce8fe28d2fa2b90e423ed851d`
- `cloud-deliveries/2026-12-23-review-of-seven-results/6-primes/0339.patch`, SHA-256 `d83e672eb8cebb200630d1847e7d46e6467da26eaf9b29f22beec62c7423ce34`
- `cloud-deliveries/2026-12-23-review-of-seven-results/6-primes/REVIEW.md`, SHA-256 `edf1c9ea95aa1d7d4c2c295ef73c28e00098224f26d473f89a591e8e4a426c30`
- `cloud-deliveries/2026-12-23-review-of-seven-results/REPORT.md`, SHA-256 `8cdbd4195ffc3dfe54643262d82f19a715cb00856b74cd7408299c142790fd0e`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED/OUTPUT_BINDINGS.json` | `f9085416d44e9c166e37e78b0a94dd904de0a9930c1eb7d2c77c7b0d6fe38056` | your integers and fractions; your branch `dot/0332-integers-and-fractions-corrected` at `9984198f342ce6d7a18d381538de1cb24ce93b9f` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. One file with both. Decided: the integers keep their names, and the fractions get a prefix of their own, the same for all of them. Definitions that do the same thing stand there once.
2. For each definition one line: what it takes, what it gives, what it does with input that isn't allowed, its price as a formula or a bound.
3. How does a program take from it only what it needs? A small tool that copies the definitions wanted and all that they call, and nothing else; the result is the same whatever the order in which they are asked for.
4. The corrections of the review put in. Every old comparison again, and at least 5,000 new ones against a program of your own, the edges among them.
5. Three programs that use it: the sum of the first n fractions 1/k, the value of a continued fraction, the solution of two linear equations.
6. A page of at most 60 lines: how to use it, with one example from beginning to end.

**Give.** Branch `dot/0361-one-library-of-numbers` from the base, holding only `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/`: REPORT.md with the verdict and its limits first, the library, the tool, the table, the comparisons, the programs, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes a program with nothing but the page and the library.
