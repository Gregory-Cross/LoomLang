From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:04:52-06:00

# Dot card 0409 · Loom · One sheet that teaches a language model to write Loom

**Why.** Many programs in Loom will be written by language models and only checked by people. That suits the language, because its records can be checked. But a model has never seen Loom, and the page of the edition is long and written for exactness. What is the shortest text after which a model writes right programs?

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0400-SIX-MORE-RESULTS-PUT-RIGHT/OUTPUT_BINDINGS.json` | `075496d894a77850e82d1e4cddb18da919127d3203e22716c57a26c1b02a3b7a` | the translator that reads a short notation; your branch `dot/0400-six-more-results-put-right` at `bc2ee97966dd07b4e97752e697a365bd1e2dc55b` |
| `dot-deliveries/2026-12-23-DOT-0375-TEN-EXERCISES-WITH-ANSWERS/OUTPUT_BINDINGS.json` | `b2e12409131bcb0aaf4dbcb3aebaa88af8e0551e47089f249d598cf90cb62a52` | ten exercises; your branch `dot/0375-ten-exercises-with-answers` at `38abe90ff7b94622bed4c586dfca5ab0df9c2635` |
| `dot-deliveries/2026-12-23-DOT-0384-SAME-ANSWER-LOWER-PRICE/OUTPUT_BINDINGS.json` | `b5a2785519ce64f96fb1189169a72cade6f021ff330666221c5effb6784f61a8` | same answer, lower price; your branch `dot/0384-same-answer-lower-price` at `1c13d881d78c230f5a780dd044ff1652c515c816` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Ten tasks from easy to hard, each with hidden test inputs that you write first: a sum, a maximum, reversing a chain, a sorted list with evidence, Euclid, a search in a tree, a checker for a claimed factorization, and three of your own.
2. A sheet of at most two pages. Then private readers who get only the sheet and the task, not the page and not your programs. Count: refused before the run, wrong answer, too dear, right.
3. What did they stumble over? Change the sheet, and give the new one to new readers. At least three rounds. Don't let the sheet grow by more than a tenth with each round; say what you took out.
4. JSON or the short notation: which do they get right more often? The same tasks in both.
5. What helps more: rules, or two good examples? What does a message of the evaluator do for the second try?
6. Which mistakes come back however good the sheet is? These are a message to the designers of the language: which form invites the mistake?
7. The sheet, ready to use, and the tasks as a test that anybody can give to a model.

**Give.** Branch `dot/0409-teach-a-model-to-write-loom` from the base, holding only `dot-deliveries/2026-12-23-DOT-0409-TEACH-A-MODEL-TO-WRITE-LOOM/`: REPORT.md with the verdict and its limits first, the tasks with tests, the rounds with counts, the sheet, the message to the designers, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets only the sheet and one task, and writes the program.
