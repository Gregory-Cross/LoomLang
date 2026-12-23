From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:04:46-06:00

# Dot card 0366 · Loom · When a program's names are words of the record

**Why.** A reviewer has just found that one of our comparers refuses right runs when a program calls a choice "formed" or a definition "interned", because it looks for these words in the text of a line. A program may use any name that the pages allow. Every tool that reads records must bear that.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. All words that can stand in a record or in the public answer of edition 3: names of members, tags, kinds, endings, builtin names. From the pages and from real records, each list on its own, then compared.
2. Which of them may be the name of a definition, a parameter, a choice, a case, a site or a rule's variable? What do the pages say, what does the evaluator do?
3. A small set of starts that uses every such word as a name in every place where it may stand, and beside it the same starts with harmless names. The records must differ in nothing but these names: show it with a tool of your own that reads JSON and doesn't search text.
4. The same for names with a quotation mark, a backslash, characters beyond ASCII, an empty name, a very long name, where the pages allow them.
5. Which tools on public branches search the text of a record? Read them; for each a start that misleads it, or the reason why there is none.
6. The set in a form that any comparer can run at once: starts, expected records, one page that says how.

**Give.** Branch `dot/0366-words-of-the-record-as-names` from the base, holding only `dot-deliveries/2026-12-23-DOT-0366-WORDS-OF-THE-RECORD-AS-NAMES/`: REPORT.md with the verdict and its limits first, the lists, the starts with their records, the tool, the misled tools, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It adds ten names of its own and looks for one that you forgot.
