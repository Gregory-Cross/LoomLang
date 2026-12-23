From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:44:24-06:00

# Dot card 0388 · Loom · Every way a run can end

**Why.** A review of our new pages for visitors found three untrue sentences. All three were about how runs end: a grant used up exactly, a loop that never ends, a refusal that replaces the record. Everything in the middle was right. So the endings deserve a look of their own.

Also inputs, from the branch `claude/cloud-2026-12-23-pages-for-newcomers` at commit `dafa665b82c3c08d9456db8734aed7fe509691dd`:
- `cloud-deliveries/2026-12-23-pages-for-newcomers/newcomers.patch`, SHA-256 `4eb4c0a25c3c59af85764c5bb1aae317e18b702ec10348ff96e0d21ce3c4ee0b`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/README.md`, SHA-256 `47d44d6ff999c575c6e1dfe6d3b218bb8e8556305a3e2338ec8b010125edf098`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/MESSAGES.md`, SHA-256 `1dec093beb12da8730587a2a7fc2dd5e2d775d419c9435797e595b3f33e1370b`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RECORD.md`, SHA-256 `33421206a34ed9b2222a02d8431da09bb1dad14c43ac1f1d4d3a8f184c0d5202`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RUN.md`, SHA-256 `98b7e40ba8a020e54346c8e30569c2cdbb927d1f11fbe610d08dc63998c590fe`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/SHEET.md`, SHA-256 `35fc739c5b789bdd927df314a6ea18452cb03b42447e21089b10e3dd7a9cda68`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/WRITE.md`, SHA-256 `3c7b8032b7c455b7fdee550f82e54bc5019a7ff087794b3fa41cfdcdd2f57cc5`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/first.json`, SHA-256 `2f9da94d544114c28b50fb0db227eb2b7755c497344508ea1038165154f7804b`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/no-solution.json`, SHA-256 `6c0097c986e5235fdf2867a9d631668b15c1d96cde40f31fba92d94e4739a1a5`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/read_record.py`, SHA-256 `0aa8b33475fe68ad668a2e39bce101f9c007faa0225b19e4d1b97e94caadfeb4`
- `cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/times.json`, SHA-256 `571cf9afabee81554496419ae6516c106d11c9e10cf6246451432083149cb694`

Also inputs, from the branch `claude/cloud-2026-12-23-pages-and-proofs-review` at commit `3ad7b2a553825c977e50e6ac22f592fbb75034b8`:
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/MAY-BE-TOLD.md`, SHA-256 `52afeea8649847804ef7b23e2042621ada9201c1c6c44edc7c6f7ed9f63fc9f0`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/PAGES-REVIEW.md`, SHA-256 `ec6503460508817f86da7ffd9aa9bdb7e21f7bba4238dbf7e768209721674891`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/READERS-GOALS.md`, SHA-256 `476b5bd782f8e85d5aadd4e13f93b58662290bce615a3da4364d890e7af89183`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/SENTENCES.md`, SHA-256 `490a0f322039dcf287e54976c481518d0771ee2f5cac258bccaa2b3bfb1e9662`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/checks/browser.cjs`, SHA-256 `e417c69f243a480c4c99d4a6b20c3874311f7b73221920a4534f57b3d26a037a`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/checks/browser.txt`, SHA-256 `613da1983ef038754b926ae835f2065823d7af518cb3c683e443658258f19adf`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/checks/follow.py`, SHA-256 `c74fa5b3885f6cf54dd0f071128e7bd6be10bd06a6b489af97a99547a0e4bc4e`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/checks/follow.txt`, SHA-256 `f89031379b95f6cb028c6ae91f0efaa4bbe1f3490f5fa963de13fd824cfbaf5b`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/checks/planted.txt`, SHA-256 `cec650b6aa1bb2d92aed7b4b50a0ab2bfc1de4319b47c9b906e348a9b1c7a8fe`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-one/corrections.patch`, SHA-256 `0e318c11cf20361e9f57f2678c47561b08e555d6941062f99c075e30c8b64903`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0350-WHAT-THE-MESSAGES-SAY/OUTPUT_BINDINGS.json` | `8891b4b3831b31284e5109e49249350a136c1cc14737b571eb3e7afc8954cfb8` | what the messages say; your branch `dot/0350-what-the-messages-say` at `7fe3d4286746255a29b85961711f71f3dc18584e` |
| `dot-deliveries/2026-12-22-DOT-0287-TWO-HUNDRED-STOPS/OUTPUT_BINDINGS.json` | `df57db11a4ee491c60adf5bff1432ba478809058fd199d4d6b98e6c01347faba` | two hundred stops; your branch `dot/0287-two-hundred-stops` at `cfc2e1886703958894101b27d2ada0731dcc7338` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. All endings from the edition's page: what can happen before the run, at each step, and at the last one. A table: the ending, its cause, exit code, what is written where, what is paid.
2. For each the smallest start, with your prediction written first. Then the borders: a grant that is exactly enough, one less, one more; a run that stops at its very first step and at its last; two causes at once, and which one wins.
3. The same with both observers, and with rules, waiting calls and self-calls.
4. Every sentence on the visitors' pages, with the corrections, that speaks of an ending: true or not? A patch for each that isn't.
5. What do the two helper programs of those pages print for each ending? Is there one where a visitor would believe something false?
6. A page of at most 60 lines, "How a run can end", for visitors, in the words of the other pages.

**Give.** Branch `dot/0388-every-way-a-run-can-end` from the base, holding only `dot-deliveries/2026-12-23-DOT-0388-EVERY-WAY-A-RUN-CAN-END/`: REPORT.md with the verdict and its limits first, the table, the starts, the checked sentences, the patch, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It predicts ten endings from the page alone and runs them.
