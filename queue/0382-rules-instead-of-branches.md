From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:05:03-06:00

# Dot card 0382 · Loom · Definitions by rules: your programs written the other way

**Why.** Since this morning compiled programs can have definitions by rules, as long as one rule always fits. The tests of that were written by the people who built it. Programs written for another purpose find other mistakes. And nobody knows yet when rules are the better way to write.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals` at commit `64f2f3fb949137669696d160c54941b1ba59e4c9`:
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/build_reference.sh`, SHA-256 `d1bb206d6e673f91632f17e34cb7c959b56af14abf4de9d75e84baf23073500e`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/linux_images.py`, SHA-256 `c6d896b84518d16f9fe231bc5d7f22163b83afc5fc2d850056847b928b60b247`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/io.h`, SHA-256 `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572`
- `cloud-deliveries/2026-12-22-review-of-stops-and-refusals/shared/compiled/include/windows.h`, SHA-256 `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |
| `dot-deliveries/2026-12-23-DOT-0353-PELLS-EQUATION-WITH-EVIDENCE/OUTPUT_BINDINGS.json` | `aea17e2d0fdf63bc9593879caee697f15b6036f054c564411023357c0a5002f7` | Pell; your branch `dot/0353-pells-equation-with-evidence` at `6a95197dbd2efa47a7ee91f959e57a2dda0e6bd1` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read what the edition says on rules: the order, what binds, what is recorded, what is paid. Write down for ten small programs what must come out before you run them.
2. Rewrite eight definitions of your library and three of your checkers with rules. Where is it shorter, where clearer, where neither? What does a call cost in both ways?
3. The same answers on all old inputs, and the price as you worked it out.
4. Twenty programs that lean on the hard corners: heads that overlap, a head deep inside tuples and choices, the same number tried by many rules, a self-call that begins again at the first rule, a rule that never fits, a planned stop just before and after a match.
5. Where your workshop can compile for Linux: all of them compiled, whole records compared. A difference is the result that we look for most; give the smallest start. What the compiler refuses is counted apart, with its words.
6. When should a writer take rules, and when branches? Half a page with two examples.

**Give.** Branch `dot/0382-rules-instead-of-branches` from the base, holding only `dot-deliveries/2026-12-23-DOT-0382-RULES-INSTEAD-OF-BRANCHES/`: REPORT.md with the verdict and its limits first, the expectations, the programs, the comparisons, the half page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It writes five programs with rules that overlap and works out the record by hand.
