From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:43:16-06:00

# Dot card 0448 · Loom · The answer as a table, ready for the page

**Why.** A value that is used twice is written out twice in the answer; twenty doublings make a million copies out of a price of a few dozen. A form without this was reviewed and found right with one correction. The owner hasn't decided yet; when a yes comes, the sentences and the expected records should lie ready.

Also inputs, from the branch `claude/cloud-2026-12-23-four-ideas-review` at commit `765baec31a2821dd91bc0bc8c0f1a5a6006bd44b`:
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/accesses.patch`, SHA-256 `1fa996605447a3483a516f2c678ccd7d4af0791725afa105d4f9ae9f9abc9e85`
- `cloud-deliveries/2026-12-23-four-ideas-review/OWNER.md`, SHA-256 `9cb5c66e32abf95e91ad50c4cf4e1801ade57f98ba592e594202e0ce07f1b8c5`
- `cloud-deliveries/2026-12-23-four-ideas-review/REPORT.md`, SHA-256 `e74af1ef1d86cee79f0f33568da82ef3f2a60e1830adfd0d00e9ad93b1486fbc`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/RECORD.md`, SHA-256 `a7e7d6db4a8111dbdd5ae2e121ad32ab0299095d113ab04dcfb5c5f4f82e5b36`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/design-15-13.patch`, SHA-256 `8ab967d0893c89fdc68e431b1c2818c01690c60459fa94a70e98395279737ff8`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0391-THE-ANSWER-AS-A-TABLE/OUTPUT_BINDINGS.json` | `e6b1c26aa4de8c0e5543b8d2526dee7f4f9ba54b65e23cfe8037e6a1f8188558` | the answer as a table; your branch `dot/0391-the-answer-as-a-table` at `8e7aefee2161ae89af4c1b34987feea39c62c76c` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |
| `dot-deliveries/2026-12-23-DOT-0439-PRICE-AND-TIME/OUTPUT_BINDINGS.json` | `91b37689109d3d05f5a846b1dee0497b58da0b220c355771d4349d1581d82bc0` | price and time; your branch `dot/0439-price-and-time` at `3ef12f2c7c7b30ec8a21f1a7a99fa530a6fd9a6d` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The rule as sentences in the style of the page, with the correction of the review in it: the answer always as a table, a list of the reads with each part once, nobody pays for either. One text and only one for each value.
2. Every sentence of edition 3 that changes, old beside new. What stays of the limits on depth, reads and bytes, and with which numbers?
3. Your evaluator with the new form; 2,000 drawn programs with much sharing; the old answer can be made from the new one, byte for byte, where the old one exists.
4. Expected records for 60 starts: sharing, nesting, large numbers, empty tuples, cases, the largest that is allowed and the smallest that isn't.
5. What does a person see? The same three answers old and new; is the new one still readable without a tool?
6. Ways in which two builders could write different tables from your sentences. Close each.

**Give.** Branch `dot/0448-the-answer-as-a-table-on-the-page` from the base, holding only `dot-deliveries/2026-12-23-DOT-0448-THE-ANSWER-AS-A-TABLE-ON-THE-PAGE/`: REPORT.md with the verdict and its limits first, the sentences, the records, the converter, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes the table of one answer with two shared parts from the sentences alone.
