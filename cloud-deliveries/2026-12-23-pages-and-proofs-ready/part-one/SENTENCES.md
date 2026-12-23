# Which wording was chosen, and why

SOURCE: `checks/sentences.py` compares the reviewed pages (newcomers.patch, corrections.patch, after-names.patch) with the joined pages (`d0398/JOINED.patch`) sentence by sentence. It finds 54 places. Its full list, with both wordings and the chosen one, is [checks/sentences.txt](checks/sentences.txt); the numbers below are the numbers there. **R** = reviewed wording taken back, **J** = the joined idea kept, **O** = own wording. No joined sentence was kept word for word except "The call itself was paid", shortened.

The main reason, called **(ran)** below: the joiner had no evaluator and wrote "not rerun". Everything was rerun on today's main, so the caveat is gone.

## README.md

| No. | Reviewed | Joined | Chosen | Why |
|---|---|---|---|---|
| 1 | "a fixed price for each operation" | "priced operations were reached", "obtained values" | O | The reviewed words can be read as one price for all additions. The joined ones need a dictionary. Now: "The prices stand in a fixed list." |
| 2 | "Nothing is proved, nothing is accepted" | "Its main compiler theorems and full acceptance are still owed" | O | Since today's main has proofs about a Lean text, "nothing is proved" needs its limit: "No part of it has been proved correct …" |
| 3 | "It runs edition 3, the newest set of rules" | not rechecked | R | (ran) |
| 4 | "room for new values"; "with less work" | "new logical cells"; W 36 and 35 spelled out | O + J | The number 35 and the pointer to the equations are the joiner's. Construction is explained by the example: three binary digits of 7. |
| 5, 6 | five pages | five, plus a guide | O | Six numbered pages. |
| 7 to 9 | "no multiplication, no fractions and no text"; "agrees with the playground"; "None yet" | "primitive", "text-valued"; not rebuilt; "conventional source syntax" | R | Shorter and true. The comparison with the playground was rerun: same output as the file in the repository. |
| 10 | "There are no types." | "instead of a single type notion" | R | That is what AGENTS.md and the old front page say. |
| 11 | `C:\Users\...` | "internal work folders" | R | Text of today's main. A visitor meets these paths and can recognise them. The dots stand there; no real path is shown. |
| Proofs row | | | O | One sentence more on `reference/lean/E3`, which is new on main. |

## docs/start/RUN.md

| No. | Chosen | Why |
|---|---|---|
| 1, 2, 4, 5, 7, 9, 10 | R | (ran) The joined page had also lost the `apt-get` commands. |
| 3 | R | It is what the playground's own README says of itself. |
| 6 | R + O | The joiner's fact is kept in one plain sentence: if your file breaks a rule, the old record stays. |
| 8 | O | **904 runs was untrue today: it is 936**, ten of which must be refused. "On Windows the script can't start" is new. |

## docs/start/WRITE.md

| No. | Chosen | Why |
|---|---|---|
| 1 to 6, 8, 9 | R | Clearer and true; 6 (ran). The joined 2 and 3 speak of a "selection triple" and "semantic faults" to a beginner. |
| 7 | J, plainer | True and missing before: a `let` that ends in a `case_of` is refused too. |
| new | O | How to run one's own file. No page said it beside the first program. |

## docs/start/RECORD.md

| No. | Chosen | Why |
|---|---|---|
| 1 | R + J | `let` also adds a line without a price: true, taken over. The rest is on page 5. |
| 2 | R | (ran); "on Linux" added. |
| 3 | R + O | That a price can be `null` is true. It stands where a reader meets it, under "A run that stops". |
| 4 | O | The joined paragraph is right but hard. Now: the same name always means the same value, two values with different names can be equal too. `interned` is not named: a newcomer has never seen it. |
| 5 | R | Says the same in fewer words; the limits stand in the list below it. |
| 6 | R + O | New: run the start again and compare the bytes. |

## docs/start/MESSAGES.md

| No. | Chosen | Why |
|---|---|---|
| 1 to 3, 8, 11 | R | Clearer. "Canonical purchase" means nothing to a visitor. |
| 4 | J | True and useful. |
| 5, 6, 7 | O + J | Three facts of the joiner, in plain words: "usually", the row `Ended:`, "Most messages". |
| 9 | R + J | Numbers in binary exist too. |
| 10 | left out | Stands on page 2. |
| 12 | R + O | First the likely cause, then the table. |
| new | O | The message for a label other than `K0` and `H0`, new on main. |

## docs/start/SHEET.md

| No. | Chosen | Why |
|---|---|---|
| 1 | R + J | The binary form gets one sentence with an example. The joined example `111` doesn't show which digit is first. |
| 2 | O | The reviewed row was not exact: a case of another choice gives none, not E. |
| 3 | R | Clearer; the exception is the next sentence. |
| 4 | J, plainer | A price that uses up exactly what is left is still paid. |
| 5 | R | The details are on page 5. |
| 6 | R + O | How to ask for the longer report. No page said it. |

## docs/start/ENDINGS.md, unmatched.json, interrupted.json (only in the joined pages)

Kept as a page, **written anew** (O). The joined text was 58 lines of single rules in specialist words, without a table. It asked the reader to call the evaluator by hand. The facts and the numbers for W and C are the joiner's; all were run. The two examples do the same as before, but are laid out like first.json and carry readable names.

## The older pages

The hunks of the reviewed patch are taken over, with these changes (O):

- **reference/ocaml/README.md**: the new sentence stands in line 3 and not in a line of its own. Other pages cite this file by line number, and two more lines would have moved every one.
- **DESIGN-EXPLAINED.md**, 13.7: line numbers of `run.py` had moved, so functions are named instead. 13.1: thirteen suites, not twelve; two quotations of PROGRAM-INPUT.md now have today's words. One of them is the rule for names, which edition 3 no longer shares. 13.6: a citation by line became a link.
- **WHERE-TO-PICK-UP.md**: "of all 13 suites".
- **HOW-IT-WAS-BUILT.md**: as reviewed.

## linux-quickstart.py (code)

As reviewed, with two repairs: `suites` knows the starts that must be refused, and an evaluator that breaks off is `No answer:`, not `Refused:`.
