From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T11:43:12-06:00

# Dot card 0447 · Loom · Evidence that grows with the square

**Why.** You found it: a tuple of j parts, thrown away at once, costs 3j+3, but its record repeats at each part all the parts before it, j(j-1)/2 entries. With 256 parts the record has 11 MB. Nested calls and bindings do the same. In our large runs the volume of the record was the first wall. This growth isn't needed for the truth of the record; it comes from its form.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Edition 3 stays as it is. This is about the next edition's record.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0445-PRICE-AND-TIME-FINISHED/OUTPUT_BINDINGS.json` | `e423c54f021884316ac3672233dc73ec99085a0641f555f65e52ac17ecc11c38` | price and time; your branch `dot/0445-price-and-time-finished` at `9026ad34d774862b5ff6f3a414573e61d6f06e7a` |
| `dot-deliveries/2026-12-23-DOT-0425-A-RECORD-WITHOUT-THE-VOLUME/OUTPUT_BINDINGS.json` | `ad24a7e48f2f2f3c68977a554b944964abb26f2e1733b95850d308f4126a76f7` | a record without the volume; your branch `dot/0425-a-record-without-the-volume` at `a5a0a5c892a3ae2ef757cc8dedbfaa5b359cf124` |
| `dot-deliveries/2026-12-23-DOT-0411-A-SHORT-RECORD/OUTPUT_BINDINGS.json` | `ac8b525010e960a80f9ad5c323c58987cb7a3c16f4383ee09bcb55f9cd97b26f` | a short record; your branch `dot/0411-a-short-record` at `777520687ff25794011498934416ec8ba43542a5` |
| `dot-deliveries/2026-12-23-DOT-0442-WHEN-IS-A-RECORD-RIGHT/OUTPUT_BINDINGS.json` | `bd8b530a86c6e3122ec04dd79423c7b3caf6233c3c225369d82e46e4be2f77c1` | when is a record right; your branch `dot/0442-when-is-a-record-right` at `f0c2b2d090e302eff3c92139a50e46e344df2e92` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Every member of the record that repeats something already written: what, how often, and how large it becomes in the worst case. By reading the page, then measured.
2. For each: who needs the repetition? A checker that sees one line alone, a checker with memory, a person. Your list of rules in 0442 says which rules read it.
3. Three forms without the square, among them 'only what is new, and a pointer to the line before'. For each: the exact rule of writing, one text and only one for each run, what a reader of a single line can no longer say.
4. Your lean, written as sentences for the page, exact enough that two people write the same bytes.
5. The two forms carry the same: a program each way, on your 2,000 records and ten large ones; sizes before and after.
6. What changes in the evaluator and in compiled programs: which places, how much memory less.
7. The best argument for leaving it as it is.
8. One page for the owner, 25 lines, plain words, one question.

**Give.** Branch `dot/0447-evidence-that-grows-with-the-square` from the base, holding only `dot-deliveries/2026-12-23-DOT-0447-EVIDENCE-THAT-GROWS-WITH-THE-SQUARE/`: REPORT.md with the verdict and its limits first, the table of repetitions, the rule, the converters, the page for the owner, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets three lines of the new form without the others and says what it can still check.
