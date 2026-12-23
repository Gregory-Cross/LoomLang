From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:04:52-06:00

# Dot card 0369 · Loom · The drawing of a run, repaired and with prices

**Why.** Your drawing of a run came back from a review: it refused every ordinary run that adds two numbers, and it drew some false records. The reviewer has repaired both and is now an author of it. What nobody has done yet is to show what each event costs, and that is what is special about a run here.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-eight-results` at commit `8c5322c7b3feda8a6a6913b07db8fd822c69f1bc`:
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/EXPECTED.md`, SHA-256 `07bfd22416473bf90841fe5dcd81ac3170c153a555e5f80e3769bf8134070d4b`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/RESULTS.log`, SHA-256 `becf1f13fd2b072fae55b8046f4066d72943dcc83f32339999a25b771cf22771`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/REVIEW.md`, SHA-256 `ee02e642f56810db2be7cf645f13197a2bb5521e677d6ca364e0f93896f2484d`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/check_picture.py`, SHA-256 `372bb0791886f9e6408b882a06cd2a94eaf2b0ca8b6b3a75cba2f50f58860ba0`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/clip.js`, SHA-256 `fe75c65d2a9bf7b452c31f6454853997f1878ff6ae775e447c23be65966e3309`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/corpus.py`, SHA-256 `e0620215675e7da818428047d22c54d308da235d538ab1f944614b5c2471d346`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/corpus_draw.py`, SHA-256 `956bfef3456391d990a2ff9974a5583378932e27858b3b1e95a924ad90a8296e`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/delivered-direction-lie.png`, SHA-256 `bffb61cc3720c95ce29f075646f85f1b5549787087fa5638bb7579a8282c7eab`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/delivered-phone.png`, SHA-256 `9b9077224bd7c04ad49790e9c514695fb5cab8c4eb5b624d20b44c26d50e0e67`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/draw.patch`, SHA-256 `247816d19aaf0995175bc1b6b546fbe755ebdd8460af9a0b25377744b14ea664`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/hostile.py`, SHA-256 `d75d2e2138081b84d3d3628b738ed610564b59d35bf2cf7ee1d3fd45fd8fffab`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/look.js`, SHA-256 `3175f5f7b3ef305f3c75e50a40ff919338aa66224ce4adfe75518635e2df1880`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/make_records.py`, SHA-256 `0f70032f6511b2b242d7704d687a79de58df9e2cea34a6d8699cfed4c7deef5f`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/one_number.py`, SHA-256 `81cd4eebb552990b69f569dbff9aa78f73b1854eefeca85e24f2ea64c6084223`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/patched-names-phone.png`, SHA-256 `918d4a3642730925c89e0974561820b1bd9ef26b248b744c2723408cd030afdf`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/patched-phone.png`, SHA-256 `3067f8315a343dd3d904044202271a9f8d7ea96ff4a0f6603c8e782276d69027`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0347/plant.py`, SHA-256 `9871540d1bf34964ae020e64a2e673304e1fffdafe8d65eb0819f5024b7496f3`
- `cloud-deliveries/2026-12-23-review-of-eight-results/REPORT.md`, SHA-256 `c42c5bbd35d3191554ee18052bcf9efe7bde4b18f5380237a1c2470dd0679909`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0347-AN-EVENT-BY-EVENT-DRAWING/OUTPUT_BINDINGS.json` | `d305762a58d67a23e88e3cad61c3a1821fb334c1397026c7bcd8463cd4054d3b` | your drawing of a run; your branch `dot/0347-an-event-by-event-drawing` at `46f87bfab4b6f83a885d491931b4cfc43ef89fa5` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read the reviewer's repair as somebody else's work: each line, with your own false records. Does it refuse anything that is right? PASS or RETURN.
2. Decided since then: the k-th value formed in a run is value k, without exception, and the member `interned` goes. Make the drawing bear both, the record of today and the one to come.
3. Add the price: what each event costs in work and construction, and what is left of the grant, so that one sees at a glance where the price of a run comes from. At the width of a phone, and without colour.
4. Ten runs drawn, among them a refusal, a cut, a stop, a jump and a rule. Look at each picture as an image.
5. A thousand events: what does the picture leave out, and does it say so?
6. Give two pictures to two private readers who don't know the project: what do they read in them? Correct what they read wrongly.

**Give.** Branch `dot/0369-the-drawing-with-its-prices` from the base, holding only `dot-deliveries/2026-12-23-DOT-0369-THE-DRAWING-WITH-ITS-PRICES/`: REPORT.md with the verdict and its limits first, the verdict on the repair, the tool, the pictures, the readers' remarks, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It draws one run by hand from its record and compares.
