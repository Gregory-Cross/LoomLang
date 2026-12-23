From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T17:05:26-06:00

# Dot card 0507 · Loom · The page of edition 4: three things that nobody has checked

**Why.** The page of edition 4 has been read by an independent reviewer, who wrote an evaluator from it and found no difference in 31,626 runs. The review lists what it did not do. Three of those things need no installed compiler and are yours. The page and the review are in the two folders below: page/ in the first, text/ with patches in the second.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.


Also inputs, from the branch `claude/cloud-2026-12-23-page-four` at commit `eb2b8a772a513c786cb699a0a019d79e3e56fa26`:
- `cloud-deliveries/2026-12-23-page-four/page/DIVISION-PRICE.md`, SHA-256 `72ba392fae227912e031bce4096226ce65ea1c014369b8ec67e3a81f141461af`
- `cloud-deliveries/2026-12-23-page-four/page/EDITION.md`, SHA-256 `92d42d51da876143e2d567e1e506a8a7da96c70464721c94995cf98bf2d59291`
- `cloud-deliveries/2026-12-23-page-four/page/MEMBERS.md`, SHA-256 `edddb1c5423a84eace96c8c65759d303eca656361767e549704be83f8b16047c`
- `cloud-deliveries/2026-12-23-page-four/page/descriptor.json`, SHA-256 `7108c8e0490a9eef4dd70c14b568f3be012a1584d4a8d77c34ce02b455d409d4`

Also inputs, from the branch `claude/cloud-2026-12-23-page-four-review` at commit `236396d22d2180dd16d9b4b742036b0271476750`:
- `cloud-deliveries/2026-12-23-page-four-review/1-PAGE-ALONE.md`, SHA-256 `7a3ab75f98b7253e22f7f98a4547a1a054b28268ddcf03a5700981683c16b279`
- `cloud-deliveries/2026-12-23-page-four-review/2-7-PARTS.md`, SHA-256 `8edf593f90f1de1bc859aedcb6680d2107d01c2218750c39c736254fd0189f54`
- `cloud-deliveries/2026-12-23-page-four-review/REPORT.md`, SHA-256 `002e0755103219d3d68d786ccef337f529103b07719d5bb26181d96fe4bc5e92`
- `cloud-deliveries/2026-12-23-page-four-review/text/1-must.patch`, SHA-256 `4e8762287791877bd17b81b2e3130faa5d3d4cf82dd873b24bd04efdcef2a39f`
- `cloud-deliveries/2026-12-23-page-four-review/text/2-should.patch`, SHA-256 `4ef946a400a4f382e077986be262576b43081cf99d51a7f2b2989324062b0ba2`
- `cloud-deliveries/2026-12-23-page-four-review/text/3-may.patch`, SHA-256 `d92fda79f61fab08c50e889a8679ef1036112d7171baae720ee36a2a01b03054`
- `cloud-deliveries/2026-12-23-page-four-review/text/all-yes.patch`, SHA-256 `1aba32ad1f6b30bd85179b4114a188bde748ec47b9df9edee90974abcb1fef9a`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `4f07c55f64c65d85cfdf6802b48e21183f93eb77`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `docs/start/CHECK-A-RECORD.md` | `a14c53907e82f88d275b2f823cfbb8505466df12ec9ff6afc8670f4dc27a18c4` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Make the page with 1-must.patch and 2-should.patch on top of page/. Say whether they apply cleanly. Everything below is about this text.
2. The formulas in descriptor.json by program: for each formula there, a value from the descriptor and a value from the page's words, over all small widths and a drawn sample of large ones. Every place where a formula can't be evaluated without a guess.
3. Older rules: E4-h names pages that no longer hold. Look for sentences of older pages that contradict the new page and are not named there, and for named ones that still hold.
4. The changed sentences, read by three people who know nothing: each gets only the page and three situations per changed sentence, and says what an implementation must do. Situations with a wrong line before a limit, and with a run that has no storage left, are among them.
5. For every doubt: the exact sentence that would have prevented it, not longer than the old one.
6. Nothing here decides a question that is marked as the owner's; name the ones that your findings touch.

**Give.** Branch `dot/0507-the-page-of-edition-four-last-things` from the base, holding only `dot-deliveries/2026-12-23-DOT-0507-THE-PAGE-OF-EDITION-FOUR-LAST-THINGS/`: REPORT.md with the verdict and its limits first, the three checks and the sentences, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It takes your ten strongest findings and tries to show for each that the page already answers it.
